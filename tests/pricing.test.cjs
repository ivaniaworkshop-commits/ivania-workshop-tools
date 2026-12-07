'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const html=fs.readFileSync(path.join(__dirname,'../calculadoras/precios/index.html'),'utf8');
const scripts=[...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)];
for(const [i,s] of scripts.entries()) new vm.Script(s[1],{filename:`inline-${i}.js`});
const engine=html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1];
const {pricing,hourly}=vm.runInNewContext(engine+'\n;({pricing,hourly})');
const near=(x,y)=>assert.ok(Math.abs(x-y)<=1e-8*Math.max(1,Math.abs(y)),`${x} != ${y}`);
const p=(d=0,v=0)=>pricing(100,1000,60,20000,d,v);
const cases=[
 ['base profit',()=>near(p().a.profit,20000)],
 ['price +1%',()=>near(p(1).b.profit,21000)],
 ['price +1%, volume -3%',()=>near(p(1,-3).b.profit,19770)],
 ['discount 10%',()=>near(p(-10).b.profit,10000)],
 ['discount volume threshold',()=>near(p(-10).requiredChange,100/3)],
 ['increase loss threshold',()=>near(p(1).requiredChange,-100/41)],
 ['break even',()=>assert.equal(p().a.breakEven,500)],
 ['hourly Muse case',()=>near(hourly(23000,0,160,60,30).rate,23000/.7/96)],
 ['hourly article case',()=>near(hourly(30000,0,160,60,0).rate,312.5)],
 ['negative price rejected',()=>assert.throws(()=>pricing(-1,1000,60,20000,1,0))],
 ['zero hours rejected',()=>assert.throws(()=>hourly(23000,0,0,60,30))],
 ['reserve 100 rejected',()=>assert.throws(()=>hourly(23000,0,160,60,100))],
 ['zero contribution no break-even',()=>assert.equal(pricing(60,1000,60,20000,0,0).a.breakEven,null)],
 ['zero volume',()=>near(pricing(100,0,60,20000,1,0).a.profit,-20000)],
 ['elasticity counterexample',()=>near(p(1,-2.62).b.profit,19925.8)],
 ['negative contribution no threshold',()=>assert.equal(pricing(50,1000,60,20000,0,0).required,null)],
 ['negative base profit percent undefined',()=>assert.equal(pricing(100,100,60,20000,1,0).pct,null)],
 ['complete loss of sales',()=>near(p(1,-100).b.profit,-20000)],
 ['invalid volume change rejected',()=>assert.throws(()=>p(1,-101))],
 ['nonfinite result rejected',()=>assert.throws(()=>pricing(1e308,1e308,0,0,1,0))],
 ['reserve plus expenses',()=>near(hourly(20000,5000,100,50,20).rate,625)],
 ['exact decimal break-even',()=>{const x=pricing('1.2','3','1','0.6','0','0');assert.equal(x.a.breakEven,3);assert.equal(x.a.profit,0);assert.equal(x.requiredUnits,3)}],
 ['genuine fractional excess rounds up',()=>assert.equal(pricing('1.2','3','1','0.6000000000001','0','0').a.breakEven,4)],
 ['exact modified price break-even',()=>assert.equal(pricing('1','3','1','0.6','20','0').b.breakEven,3)],
 ['unsafe integer threshold rejected',()=>assert.throws(()=>pricing('1.0000000000000000000001','1','1','1','0','0'))],
 ['exact zero profit',()=>assert.equal(pricing('.1','3','0','.3','0','0').a.profit,0)],
 ['exact required units after discount',()=>assert.equal(p(-10).requiredUnits,1334)],
 ['blank input rejected',()=>assert.throws(()=>pricing('','3','1','1','0','0'))],
 ['landing links calculator',()=>assert.ok(fs.readFileSync(path.join(__dirname,'../index.html'),'utf8').includes('href="calculadoras/precios/"'))]
];
let fail=0;for(const [name,fn] of cases){try{fn();console.log('PASS '+name)}catch(e){fail++;console.error('FAIL '+name+': '+e.message)}}console.log(`${cases.length-fail}/${cases.length} PASS`);process.exitCode=fail?1:0;
