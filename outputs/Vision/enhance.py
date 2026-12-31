from pathlib import Path
def patch(name,edits):
 p=Path(name);s=p.read_text(encoding='utf-8-sig')
 for a,b in edits:
    assert a in s,a
    s=s.replace(a,b)
 p.write_text(s,encoding='utf-8')
patch('viewer.py',[("for r in records:\n", "behaviors={r['id']:r for r in csvrows('behavior')}\nfor r in records:\n    r['diagnostics']=behaviors.get(r['id'])\n")])
patch('viewer.tpl',[('<p id="note"></p>','<p id="note"></p><details id="counter"><summary>Change the video or answer order</summary><p id="foil"></p><p id="order"></p></details>'),(" id('timeline').hidden=", """ let c=r.diagnostics;
 id('counter').hidden=!c||s!=='adapter';
 if(c&&s==='adapter'){
   put('foil','With frames from '+c.foil+' instead, the original chose '+c.original_foil_answer+' and the tuned version chose '+c.tuned_foil_answer+'. The question and options stayed the same.');
   put('order','Across three ways of ordering these options on the correct video, the original got '+c.original_order_correct+' of 3 right. The tuned version got '+c.tuned_order_correct+' of 3 right.');
 }
 id('timeline').hidden="""),('fill()\n</script>',"""fill()
function locate(k){
 if(!data.rows.some(r=>r.id===k))return;
 id('where').value='adapter';id('filter').value=/[ab]$/.test(k)?'pair':'all';fill();
 pos=list.findIndex(r=>r.id===k);show()
}
if(typeof window!=='undefined'){locate(window.location.hash.slice(1));window.onhashchange=()=>locate(window.location.hash.slice(1))}
</script>""")])
patch('verify.js',[("console.log('All 468","for(const r of data.rows){locate(r.id);assert.equal(list[pos].id,r.id);assert.equal(id('counter').hidden,r.group!=='published')}\nconsole.log('All 468"),('fs.existsSync(match[1])',"fs.existsSync(match[1].split('#')[0])")])
patch('README.md',[('The first six commands regenerate the result tables and viewer.', 'The first command verifies the training inputs and gradients. The next seven regenerate the result tables and viewer.'),('python score.py','python integrity.py\npython score.py'),('python viewer.py','python behavior.py\npython viewer.py'),('| components.jsonl','| behavior.csv and rotated_answers.csv | Predictions with swapped footage, sensitivity to option order, and three-choice log probabilities. |\n| components.jsonl'),('membership, checksums','membership, checksums'),('The training branch takes images only','The training branch uses images and timing metadata')])
patch('bundle.py',[("'tidy.py'","'tidy.py','enhance.py'")])
