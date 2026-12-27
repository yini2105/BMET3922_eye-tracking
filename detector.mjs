// Simple dark, compact connected-component detector. No anatomical or ML claims.
export function detectPupil(data,w,h,threshold=55){
 const mask=new Uint8Array(w*h),seen=new Uint8Array(w*h),queue=new Int32Array(w*h);let sum=0;
 for(let i=0;i<w*h;i++){const j=i*4,v=.299*data[j]+.587*data[j+1]+.114*data[j+2];mask[i]=v<threshold?1:0;sum+=v;}
 if(sum/(w*h)<threshold+8)return null; // covered/dark image
 const found=[];
 for(let i=0;i<mask.length;i++){
  if(!mask[i]||seen[i])continue;let start=0,end=1;queue[0]=i;seen[i]=1;let n=0,sx=0,sy=0,minx=w,miny=h,maxx=0,maxy=0,edge=false;
  while(start<end){const a=queue[start++],x=a%w,y=Math.floor(a/w);n++;sx+=x;sy+=y;minx=Math.min(minx,x);maxx=Math.max(maxx,x);miny=Math.min(miny,y);maxy=Math.max(maxy,y);if(x<2||y<2||x>w-3||y>h-3)edge=true;
   for(const b of [x>0?a-1:-1,x<w-1?a+1:-1,y>0?a-w:-1,y<h-1?a+w:-1])if(b>=0&&mask[b]&&!seen[b]){seen[b]=1;queue[end++]=b;}
  }
  const bw=maxx-minx+1,bh=maxy-miny+1,ratio=bw/bh,fill=n/(bw*bh),fraction=n/(w*h);
  if(edge||n<16||fraction>.30||ratio<.55||ratio>1.8||fill<.48)continue;
  const cx=sx/n,cy=sy/n;let ring=0,count=0;const radius=Math.max(bw,bh)*.72;
  for(let a=0;a<32;a++){const rx=Math.round(cx+Math.cos(a*Math.PI/16)*radius),ry=Math.round(cy+Math.sin(a*Math.PI/16)*radius);if(rx>=0&&rx<w&&ry>=0&&ry<h){let j=(ry*w+rx)*4;ring+=(data[j]+data[j+1]+data[j+2])/3;count++;}}
  const contrast=ring/Math.max(count,1)-threshold;if(contrast<10)continue;
  found.push({x:cx,y:cy,r:Math.sqrt(n/Math.PI),score:fill*Math.min(ratio,1/ratio)*Math.min(contrast/60,1),area:n});
 }
 found.sort((a,b)=>b.score-a.score);
 if(!found.length||found[0].score<.28)return null;
 if(found[1]&&found[1].score>found[0].score*.8)return null; // ambiguous dark blobs
 return found[0];
}
