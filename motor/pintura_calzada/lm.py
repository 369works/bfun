import numpy as np, cv2, subprocess, mediapipe as mp, sys
from mediapipe.tasks.python import vision, BaseOptions
def frames(src):
    raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf','scale=1280:720','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,720,1280,3)
fl=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/work/mp/face.task'),output_face_blendshapes=True))
pl=vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/work/mp/pose.task')))
for src,out in [('muse_in.mp4','lm_r.npy'),('muse.mp4','lm_m.npy')]:
    F=frames(src); res=[]
    for f in F:
        im=mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f))
        a=fl.detect(im); p=pl.detect(im); v=np.full(12,np.nan)
        if a.face_blendshapes:
            bs={c.category_name:c.score for c in a.face_blendshapes[0]}
            v[0]=bs['jawOpen']; v[1]=bs.get('mouthClose',0); v[2]=bs.get('mouthFunnel',0); v[3]=bs.get('mouthPucker',0)
            v[4]=bs.get('eyeBlinkLeft',0); v[5]=bs.get('eyeBlinkRight',0)
        if p.pose_landmarks:
            L=p.pose_landmarks[0]
            v[6],v[7]=L[15].x,L[15].y; v[8],v[9]=L[16].x,L[16].y; v[10]=L[0].x; v[11]=L[0].y
        res.append(v)
    np.save(out,np.array(res)); print(src,len(res),np.isnan(np.array(res)).sum(0))
