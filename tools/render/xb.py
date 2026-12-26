import sys; sys.path.insert(0, __import__("os").environ["HOME"] + '/Desktop/Iron Renaissance/art/blender/scripts'); sys.argv = ['x', '--']
import sprites as S
for i, c in enumerate(S.chunks(list(S.B_NEW), 5)): S.ground_sheet(f'b_{S.F}_x{i}', [(f'{k}.{S.F}', S.B_NEW[k], 0, 1) for k in c])
if S.F == 'azure': S.ground_sheet('t_more', [('ancient0', 'ancient_oak', 0, 1), ('ancient1', 'ancient_oak', 140, 1)])
