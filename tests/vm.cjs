const VM = require('scratch-vm')
const {ScratchStorage} = require('scratch-storage')
const fs = require('fs')
const assert = require('assert').strict
const pause = ms => new Promise(resolve=>setTimeout(resolve,ms))
async function test(name){
 const vm=new VM()
 vm.attachStorage(new ScratchStorage())
 await vm.loadProject(fs.readFileSync('examples/'+name+'.sb3'))
 vm.start()
 vm.greenFlag()
 await pause(180)
 const stage=vm.runtime.getTargetForStage()
 const sprite=vm.runtime.targets.find(t=>!t.isStage)
 assert(sprite)
 if(name==='Firefly'){
  assert.equal(Number(stage.variables.score.value),0)
  for(let n=1;n<=6;n++){
   vm.runtime.startHats('event_whenthisspriteclicked',null,sprite)
   await pause(125)
   assert.equal(Number(stage.variables.score.value),Math.min(5,n))
  }
  vm.greenFlag()
  await pause(100)
  assert.equal(Number(stage.variables.score.value),0)
 }
 if(name==='Flight'){
  await pause(4900)
  assert.equal(sprite.x,148)
  assert.equal(sprite.y,100)
 }
 if(name==='MoonQuiz'){
  vm.runtime.emit('ANSWER','5')
  await pause(200)
  assert.equal(vm.runtime.threads.length,0)
 }
 vm.stopAll()
 vm.quit()
 console.log(name,'OK')
}
;(async()=>{for(const n of ['Firefly','Flight','MoonQuiz'])await test(n)})().catch(e=>{console.error(e);process.exit(1)})

