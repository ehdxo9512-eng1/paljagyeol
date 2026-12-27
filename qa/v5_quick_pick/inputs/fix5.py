import sys
s=open(sys.argv[1]).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
one('if(n===2){setTimeout(()=>{try{xw.focus({preventScroll:true})}catch(err){}},60)}','if(n===2&&!matchMedia("(pointer:coarse)").matches){setTimeout(()=>{try{xw.focus({preventScroll:true})}catch(err){}},60)}')
one('sync();try{xw.focus()}catch(err){}\n','sync();if(!matchMedia("(pointer:coarse)").matches){try{xw.focus()}catch(err){}}\n')
one('setTimeout(()=>{try{wk.focus()}catch(err){}},120)}\n   upd();\n  };\n','setTimeout(()=>{try{wk.focus()}catch(err){}},120)}\n   upd();\n   if(on&&o.k!=="etc")setTimeout(()=>{if(hstep===1&&je.s&&je.stk===o.k)setStep(2)},260);\n  };\n')
open(sys.argv[2],'w').write(s)
