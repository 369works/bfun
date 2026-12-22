import cv2,numpy as np,re
exec(open('alinea_base.py').read())
for n,v,last,ref in C:
    A=np.asarray(fr(v,last).resize((1920,1080),1)); R=np.asarray(Image.open(ref).convert('L').resize((1920,1080),3))
    s=cv2.SIFT_create(4000); k1,d1=s.detectAndCompute(A,None); k2,d2=s.detectAndCompute(R,None)
    m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.7*b.distance]
    p=np.float32([k1[a.queryIdx].pt for a in m]); q=np.float32([k2[a.trainIdx].pt for a in m])
    M,inl=cv2.estimateAffine2D(p,q,ransacReprojThreshold=3)
    W=cv2.warpAffine(A,M,(1920,1080),borderMode=cv2.BORDER_REPLICATE)
    print(n,len(m),int(inl.sum()),np.round(M,4).tolist(),'err',round(float(np.abs(W.astype(float)-R)[60:-60,60:-60].mean()),2))
