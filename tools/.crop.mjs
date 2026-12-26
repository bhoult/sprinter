import sharp from 'sharp'; const [i,o,l,t,w,h,W]=process.argv.slice(2); await sharp(i).extract({left:+l,top:+t,width:+w,height:+h}).resize(+W).toFile(o);
