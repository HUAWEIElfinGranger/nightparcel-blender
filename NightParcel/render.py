"""NightParcel 1.1. Render a safe range of the saved native project with the same OpenImageDenoise on both backends."""
from pathlib import Path
import sys,bpy,time
def main():
 a=sys.argv[sys.argv.index('--')+1:]
 assert len(a)>=3 and a[0]=='NightParcel','Pass -- NightParcel FIRST LAST [cpu|gpu] [card-name-fragment] or -- NightParcel sample FRAME ... [gpu]'
 root=Path(__file__).resolve().parent
 bpy.ops.wm.open_mainfile(filepath=str(root/'01_project/NightParcel.blend'))
 s=bpy.context.scene
 assert (s.frame_start,s.frame_end,s.render.fps,s.cycles.samples)==(1,576,24,32)
 assert s.cycles.denoiser=='OPENIMAGEDENOISE' and s.cycles.use_denoising
 if 'gpu' in a:
  j=a.index('gpu');want=a[j+1] if len(a)>j+1 else ''
  p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
  cards=[d for d in p.devices if d.type=='OPTIX' and want.casefold()in d.name.casefold()]
  if not cards:raise RuntimeError('No matching OptiX device. Use cpu or check the model name.')
  for d in p.devices:d.use=d.id==cards[0].id
  s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
  print('RENDER_DEVICE',cards[0].name,flush=True)
 else:s.cycles.device='CPU';s.cycles.denoising_use_gpu=False
 print('SETTINGS',s.cycles.device,s.cycles.denoiser,s.cycles.samples,s.view_settings.view_transform,s.view_settings.look,flush=True)
 s.render.use_persistent_data=True;s.render.use_overwrite=False
 markers=sorted(s.timeline_markers,key=lambda m:m.frame)
 assert [m.name for m in markers]==['SH01','SH02','SH03','SH04'] and [m.frame for m in markers]==[1,145,289,433]
 start=time.monotonic()
 if a[1]=='sample':
  stop=a.index('gpu') if 'gpu' in a else a.index('cpu') if 'cpu'in a else len(a)
  for i in a[2:stop]:
   f=int(i);assert 1<=f<=576
   s.frame_set(f)
   target=root/'review'/f'NightParcel-{f:04}.png'
   target.parent.mkdir(parents=True,exist_ok=True)
   if target.exists():raise FileExistsError(target)
   s.render.filepath=str(target)
   bpy.ops.render.render(write_still=True)
   print('SAMPLE',f,s.camera.name,round(time.monotonic()-start,2),flush=True)
 else:
  lo,hi=map(int,a[1:3]);assert 1<=lo<=hi<=576
  for marker in markers:
   first=max(lo,marker.frame);last=min(hi,marker.frame+143)
   if first>last:continue
   s.frame_start=first;s.frame_end=last;s.frame_set(first);s.camera=marker.camera
   folder=root/'04_render'/marker.name;folder.mkdir(exist_ok=True,parents=True)
   s.render.filepath=str(folder/'f_')
   bpy.ops.render.render(animation=True)
   if any(not (folder/f'f_{n:04d}.png').is_file()for n in range(first,last+1)):raise RuntimeError('Frame missing')
   print('SHOT_RENDERED',first,last,round(time.monotonic()-start,2),flush=True)
 print('FINISHED NightParcel',flush=True)
if __name__=='__main__': main()
