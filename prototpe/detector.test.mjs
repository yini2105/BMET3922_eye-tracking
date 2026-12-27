import assert from 'node:assert/strict';
import {detectPupil} from './detector.mjs';
function image(discs=[],background=210){const w=240,h=120,d=new Uint8ClampedArray(w*h*4);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,v=discs.some(c=>(x-c[0])**2+(y-c[1])**2<c[2]**2)?10:background;d[i]=d[i+1]=d[i+2]=v;d[i+3]=255;}return d;}
for(const x of [70,120,165]){const p=detectPupil(image([[x,60,14]]),240,120,55);assert.ok(p);assert.ok(Math.abs(p.x-x)<.1);assert.ok(Math.abs(p.y-60)<.1);}
assert.equal(detectPupil(image(),240,120),null);
assert.equal(detectPupil(image([],0),240,120),null);
assert.equal(detectPupil(image([[1,60,20]]),240,120),null);
assert.equal(detectPupil(image([[70,60,14],[165,60,14]]),240,120),null);
console.log('7 detector checks passed: position, blank, covered, edge and ambiguous targets.');
