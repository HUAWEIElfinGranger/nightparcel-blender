"""NightParcel 1.1 | Blender 5.0.0 offline scene checks. No add-ons, network or file writes to the .blend."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
home=Path(__file__).resolve().parent
path=home/'01_project/NightParcel.blend'
def digest():return hashlib.sha256(path.read_bytes()).hexdigest()
before=digest()
bpy.ops.wm.open_mainfile(filepath=str(path))
s=bpy.context.scene;r=s.render;ls=s.objects
assert sys.flags.optimize==0
assert not bpy.utils.blend_paths(absolute=True) and not bpy.data.libraries
assert not bpy.data.images and not bpy.data.cache_files and not bpy.data.sounds
assert not s.rigidbody_world and not any(o.particle_systems for o in ls)
assert all(m.type not in ('CLOTH','FLUID','NODES','MESH_CACHE','DYNAMIC_PAINT')for o in ls for m in o.modifiers)
assert (s.frame_start,s.frame_end,r.fps,r.fps_base)==(1,576,24,1)
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1024,576,100)
assert (r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth)==('PNG','RGB','16')
assert s.view_settings.view_transform=='AgX' and 'Medium High Contrast' in s.view_settings.look
assert r.filepath.startswith('//') and r.engine=='CYCLES'
assert s.cycles.samples==32 and not s.cycles.use_adaptive_sampling
assert s.cycles.use_denoising and s.cycles.denoiser=='OPENIMAGEDENOISE'
assert s.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL' and s.cycles.denoising_prefilter=='ACCURATE'
markers=sorted((m.frame,m.name,m.camera.name) for m in s.timeline_markers)
assert [f for f,n,c in markers]==[1,145,289,433] and len(set(c for f,n,c in markers))==4
assert all(n=='SH%02d'%(i+1) and c.startswith(n+' / ') for i,(f,n,c)in enumerate(markers))
assert all(ls[n].type=='ARMATURE' and ls[n].animation_data.action for n in ('Rua','Bracket'))
box=ls['Delivery / 27'];arm=ls['Bracket']
def pos(o):return o.matrix_world.translation
def ext(o,axis):
 row=o.matrix_world[axis]
 return (min(sum(row[i]*v[i]for i in range(3))+row[3] for v in o.bound_box),max(sum(row[i]*v[i]for i in range(3))+row[3] for v in o.bound_box))
def near(x,y):return abs(x-y)<.00001
bar=next(o for o in box.children if o.name.split('.')[0]=='Grip' and o.location.x>0)
assert len([o for o in ls if o.name.startswith('Tine ')])==4
for tag in ('Upper.R','Lower.R','Upper.L','Lower.L'):
 t=ls['Tine '+tag];pad=ls['Pad '+tag]
 assert t.parent==arm and t.parent_bone=='Clamp'+tag[-2:] and t.animation_data.action
 assert pad.parent==t and not (pad.hide_render or t.hide_render) and pad.type=='MESH'
assert len([o for o in ls if o.name.startswith('Rain sheet') and o.animation_data])==3
assert len([o for o in ls if o.name.startswith('Rain ripple') and o.animation_data])==19
bmin=100.0;maxerr=0.;min_after=100.;maxjoint=0.;contact=0;checks=0;maxpaderr=0.;minground=20.;minside=20.
tracks=[];joint=[];camdist=[0.0]*4;last={};gaps={x:[]for x in ('.R','.L')};key_samples=[]
for f in range(1,577):
 s.frame_set(f)
 i=(f-1)//144;c=s.camera
 assert c.name==markers[i][2]
 if c in last:
  step=(pos(c)-last[c]).length
  assert step>1e-6
  camdist[i]+=step
 last[c]=pos(c).copy()
 q=pos(box);bmin=min(bmin,q.z)
 if f in (1,84,94,98,112,182,232,250,307,344,372,420,445,467,505,576):tracks.append([f,round(q.x,4),round(q.z,4)])
 if f==94:assert near(q.z,.214)
 if f==84:assert q.z>1.0
 if f==98:assert q.z>.29
 if 250<=f<=445:joint.append(q.x)
 for prefix,side,lo,hi in [('Grip ',-1,250,576),('Magnet ',1,182,445)]:
  for sign,suf in [(-1,'.R'),(1,'.L')]:
   target=box.matrix_world@Vector((side*.337,.167*sign,0))
   er=(pos(ls[prefix+suf])-target).length
   if lo<=f<=hi or (prefix=='Grip ' and f<=84):
    maxerr=max(maxerr,er);checks+=1
    assert er<.001,(f,prefix,suf,er)
   if prefix=='Magnet ' and f>=467:min_after=min(min_after,er)
 floor=ext(ls['Item'],2)[0]
 assert floor>-.0001
 top,bottom=ext(bar,2)[1],ext(bar,2)[0]
 assert near(top-bottom,.052)
 for suf in ('.R','.L'):
  up=ls['Pad Upper'+suf];low=ls['Pad Lower'+suf]
  uz=ext(up,2)[0];lz=ext(low,2)[1];g=uz-lz
  gaps[suf].append(g)
  assert .05199<=g<=.24801,(f,suf,g)
  jack=arm.matrix_world@arm.pose.bones['Jack'+suf].matrix
  center=pos(ls['Magnet '+suf])
  dist=((jack@Vector((0,.432,0)))-(center+Vector((.145,0,0)))).length
  maxjoint=max(maxjoint,dist)
  assert dist<.00001
  for obj in [up,low,up.parent,low.parent]:
   minground=min(minground,ext(obj,2)[0])
   minside=min(minside,ext(obj,0)[0]-ext(ls['Item'],0)[1])
  if 182<=f<=445:
   assert near(g,.052) and near(uz,top) and near(lz,bottom)
   for obj in (up,low):
    x0,x1=ext(obj,0);y0,y1=ext(obj,1)
    assert x0<pos(bar).x<x1 and ext(bar,1)[0]<y0<y1<ext(bar,1)[1]
   maxpaderr=max(maxpaderr,abs(uz-top),abs(lz-bottom))
   contact+=2
  elif center.x-pos(bar).x<.042:
   assert uz>top-.00001 and lz<bottom+.00001
 assert near(gaps['.R'][-1],gaps['.L'][-1])
 if f in (1,137,154,162,172,175,178,180,181,182,250,445,446,447,449,451,462,470,481,501,576):
  key_samples.append([f,round(1000*gaps['.R'][-1],2),round(1000*gaps['.L'][-1],2)])
for gs in gaps.values():
 for f in (162,172,451,462):assert near(gs[f-1],.248)
 assert all(near(gs[f-1],.052) for f in range(182,446))
 for a,b,sign in [(137,162,1),(172,182,-1),(445,451,1),(462,481,-1)]:
  assert all((gs[f]-gs[f-1])*sign>0 for f in range(a,b)),(a,b)
 assert near(gs[-1],.082)
assert minside>0 and minground>0 and contact==1056 and maxjoint<.00001
assert bmin>.213 and len(joint)==196 and max(joint)-min(joint)>1.95 and checks==1350
assert maxerr<.001 and min_after>2 and min(camdist)>.5 and before==digest()
result=dict(version=bpy.app.version_string,revision='1.1',cameras=[[f,c]for f,n,c in markers],camera_travel_m=[round(x,3)for x in camdist],frames=576,seconds=24,fps=24,
 joint_frames=len(joint),grip_checks=checks,offset_mm=round(maxerr*1000,4),tug_span_m=round(max(joint)-min(joint),4),released_min_m=round(min_after,4),
 rigs={n:len(ls[n].pose.bones)for n in ['Rua','Bracket']},box_x_z_m=tracks,external_paths=[],
 samples=s.cycles.samples,denoiser=s.cycles.denoiser,pad_contacts=contact,handle_diameter_mm=52,closed_frames=[182,445],opening_frames=[446,451],pads_mm_frame_R_L=key_samples,
 max_pad_contact_error_mm=round(maxpaderr*1000,4),max_wrist_error_mm=round(maxjoint*1000,4),min_finger_ground_mm=round(minground*1000,3),min_finger_carton_mm=round(minside*1000,3),source_unchanged=True)
if '--'in sys.argv:
 out=Path(sys.argv[sys.argv.index('--')+1])
 if out.suffix.lower()!='.json':raise ValueError('Use a new .json path')
 out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print('PARCEL_PASS',result)
print('JAW_PASS frames=576 per_side locked=182-445 opening=446-451 open_mm=248 closed_mm=52 pad_contacts=1056')
