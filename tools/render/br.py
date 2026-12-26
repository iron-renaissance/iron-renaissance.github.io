import sys, os
sys.path.insert(0, __import__("os").environ["HOME"] + "/Desktop/Iron Renaissance/art/blender/scripts"); sys.dont_write_bytecode = True
from sprites import *
st = {**B_AZ, **B_NEW}
ground_sheet('br', [(f'{k}.d{l}', f'{st[k]}__d{l}', 0, 1) for k in os.environ['ITEMS'].split(',') for l in (1, 2, 3)], maxw=2400)
