"""Lighting, isometric camera and contact sheet helpers."""
import bpy, math
from mathutils import Vector, Matrix
from kit import *
ELEV, AZIM = 40, 45  # degrees: classic angled RTS view from the design document


def setup(scene, w=1600, h=1000, transparent=False, samples=32):
    r = scene.render
    r.engine = 'CYCLES'; cy = scene.cycles; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.use_denoising = True
    cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 0; cy.transparent_max_bounces = 16; cy.caustics_reflective = cy.caustics_refractive = False
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = d.type == 'METAL'
        cy.device = 'GPU'; r.use_persistent_data = True
    except Exception as ex: print('GPU unavailable', ex)
    for k, v in (('denoising_use_gpu', True), ('use_auto_tile', False)):  # one pass on the graphics chip instead of tiles through the disk
        try: setattr(cy, k, v)
        except (AttributeError, TypeError): pass
    try: scene.eevee.taa_render_samples = samples
    except AttributeError: pass
    for k, v in (('use_shadows', True), ('use_raytracing', False)):
        try: setattr(scene.eevee, k, v)
        except AttributeError: pass
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.film_transparent = w, h, 100, transparent
    vt = scene.view_settings
    for t in ('AgX', 'Filmic'):
        try: vt.view_transform = t; break
        except TypeError: pass
    for look in ('AgX - Medium High Contrast', 'AgX - Base Contrast', 'Base Contrast', 'None'):
        try: vt.look = look; break
        except TypeError: pass
    vt.exposure = .55
    wo = bpy.data.worlds.get('IronWorld') or bpy.data.worlds.new('IronWorld'); scene.world = wo
    try: wo.use_nodes = True
    except Exception: pass
    nt = wo.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    if 'SkyRamp' not in nt.nodes:  # soft sky: even light for diffuse surfaces, bright horizon and clouds for reflections
        N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); rp = N.new('ShaderNodeValToRGB'); rp.name = 'SkyRamp'; L.new(sx.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[0].color = .0, (.95, .90, .80, 1); e[1].position, e[1].color = .75, (.20, .36, .66, 1); m = e.new(.25); m.color = (.55, .68, .86, 1)
        cn = N.new('ShaderNodeTexNoise'); L.new(tc.outputs['Generated'], cn.inputs['Vector']); cn.inputs['Scale'].default_value = 3.4; cn.inputs['Detail'].default_value = 7; cr = N.new('ShaderNodeValToRGB'); L.new(cn.outputs[0], cr.inputs[0]); cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = .50, .68; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cr.outputs[0], mx.inputs[0]); c = [i for i in mx.inputs if i.type == 'RGBA']; L.new(rp.outputs[0], c[0]); c[1].default_value = (1.15, 1.12, 1.05, 1)
        lp = N.new('ShaderNodeLightPath'); m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; L.new(lp.outputs['Is Glossy Ray'], m2.inputs[0]); d = [i for i in m2.inputs if i.type == 'RGBA']; d[0].default_value = (.52, .62, .80, 1); L.new(next(o for o in mx.outputs if o.type == 'RGBA'), d[1]); L.new(next(o for o in m2.outputs if o.type == 'RGBA'), bg.inputs[0])
    bg.inputs[1].default_value = .62
    for nm, rot, e, c, ang in (('Sun', (50, 0, -12), 5.6, (1, .86, .66), 1.6), ('Fill', (60, 0, 135), .45, (.6, .75, 1), 40)):
        if nm in scene.objects: continue
        l = bpy.data.lights.new(nm, 'SUN'); l.energy = e; l.color = c; l.angle = D(ang); o = bpy.data.objects.new(nm, l); o.rotation_euler = [D(a) for a in rot]; scene.collection.objects.link(o)
        if nm == 'Fill': l.use_shadow = False


def iso_cam(scene, target, width, elev=ELEV, azim=AZIM, name='IsoCam'):
    """Orthographic camera looking at target; width = metres across the longer frame side."""
    cam = scene.objects.get(name)
    if not cam: cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); scene.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = width; cam.data.clip_end = 1000
    e, a = D(elev), D(azim); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(target) + d * 200; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
    return cam


def text(scene, s, loc, size, rot, col=(.9, .87, .78)):
    c = bpy.data.curves.new('label', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; o = bpy.data.objects.new('label', c); o.location = loc; o.rotation_euler = rot
    m = bpy.data.materials.get('LabelInk') or bpy.data.materials.new('LabelInk')
    if not m.use_nodes: m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1
    c.materials.append(m); scene.collection.objects.link(o); return o
