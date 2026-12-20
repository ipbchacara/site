const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1160,height:329}});
const svg=require('fs').readFileSync(process.argv[2],'utf8');
await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<?xml version="1.0" encoding="UTF-8"?>','')}</body></html>`);
await p.locator('svg').screenshot({path:'logo.png',omitBackground:true});await b.close();})();
