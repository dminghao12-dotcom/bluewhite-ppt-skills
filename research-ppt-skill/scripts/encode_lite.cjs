// Maintainer-only encoder. The distributed Python skill never depends on Node.
const fs = require('node:fs');
const sharp = require('sharp');
sharp.cache(false);
sharp.concurrency(2);
async function encode(file, kind) {
  const img = sharp(file, { failOn: 'error' });
  if (kind === 'preview' || kind === 'layout') {
    return ['webp', await img.resize({width: kind === 'layout' ? 416 : 608, withoutEnlargement: true})
      .webp({quality: kind === 'layout' ? 46 : 56, effort: 5}).toBuffer()];
  }
  const source = await img.metadata();
  let max = {sample: 128, decor: 1440, tutorial: 480}[kind];
  if (!max) throw Error('Unknown media type');
  const alpha = source.hasAlpha && !(await img.stats()).isOpaque;
  if (alpha && kind === "decor") max=1200;
  const scaled = img.resize({width:max,height:max,fit:'inside',withoutEnlargement:true});
  if (alpha || (kind==='tutorial' && source.format==='png')) {
    return ['png', await scaled.png({palette:true, colours:kind==="sample"?32:96, effort:5, dither:0}).toBuffer()];
  }
  return ['jpeg',await scaled.jpeg({quality:kind==='decor'?78:55,mozjpeg:true}).toBuffer()];
}
(async()=>{
  const tasks = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  for (const [file, kind] of tasks) {
    const [ext, buf] = await encode(file, kind);
    fs.writeFileSync(file + '.' + ext,buf);
  }
})().catch(e => {console.error(e.message); process.exitCode=1});
