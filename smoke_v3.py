import subprocess as s,time,re, pathlib,xml.etree.ElementTree as ET
out=pathlib.Path('evidence');out.mkdir(exist_ok=True)
def adb(*a):return s.check_output(['adb',*a],stderr=s.STDOUT).decode(errors='replace')
def ui():
 adb('shell','uiautomator','dump','/sdcard/ui.xml')
 return ET.fromstring(adb('shell','cat','/sdcard/ui.xml'))
def find(label,root=None):
 if root is None:root=ui()
 return next((n for n in root.iter('node') if n.get('text')==label or n.get('content-desc')==label),None)
def click(n):
 a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds')))
 adb('shell','input','tap',str((a+c)//2),str((b+d)//2));time.sleep(.8)
def tap(label):
 for _ in range(4):
  n=find(label)
  if n is not None:click(n);return
  adb('shell','input','swipe','400','1400','400','550','400');time.sleep(.5)
 raise AssertionError('Missing control: '+label)
def check(label):
 assert find(label) is not None, 'Missing: '+label
 print('PASS:',label,flush=True)
def capture(name):
 (out/(name+'.xml')).write_text(ET.tostring(ui(),encoding='unicode'))
 (out/(name+'.png')).write_bytes(s.check_output(['adb','exec-out','screencap','-p']))
def home_resolved():
 return 'com.stillos.launcher' in adb('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.HOME')
adb('shell','am','start','-W','-n','com.stillos.launcher/.MainActivity');time.sleep(2)
capture('01-welcome')
tap('Set up Still OS  →');check('Set as default launcher');capture('02-setup')
tap('Set as default launcher');time.sleep(2);capture('03-system-role-dialog')
r=ui()
n=find('Still OS',r)
if n is not None:click(n)
for label in ('Set as default','Set default','OK','Always'):
 n=find(label)
 if n is not None:click(n);break
time.sleep(1)
manual=home_resolved()
if not manual:
 adb('shell','cmd','role','add-role-holder','android.app.role.HOME','com.stillos.launcher')
 time.sleep(1)
assert home_resolved(),'Home role unresolved'
print('PASS: HOME role resolved; UI selection='+str(manual),flush=True)
(out/'role.txt').write_text('System UI selection succeeded: '+str(manual)+'\n'+adb('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.HOME'))
adb('shell','am','start','-W','-n','com.stillos.launcher/.MainActivity');time.sleep(1)
tap('Use launcher without finishing');capture('04-home')
adb('shell','input','keyevent','KEYCODE_HOME');time.sleep(1);check('Apps')
tap('Apps');check('App Library');capture('05-library')
tap('Manage');check('Organize apps');capture('06-manage')
tap('Home');tap('Focus');check('Control center');capture('07-control')
tap('Deep focus');check('Focus session');capture('08-focus')
tap('25 min');time.sleep(1);check('End session');capture('09-running-focus')
tap('End session');tap('End');check('25 min')
tap('Plan');check('Today');tap('Add task  +');tap('Task name');adb('shell','input','text','QA%sTask');tap('Save');capture('10-planner')
assert any('QA Task' in (n.get('text') or '') for n in ui().iter('node'))
tap('Settings');check('Settings');tap('Restrictions and cooldown');check('Protection');tap('Enable strict mode');tap('Request to disable strict mode');tap('Request');check('CHANGE REQUEST PENDING');capture('11-cooldown')
tap('Cancel request');check('Request to disable strict mode')
adb('shell','input','keyevent','KEYCODE_HOME');time.sleep(1);check('Apps')
runtime=adb('logcat','-d','-s','AndroidRuntime:E');(out/'runtime.log').write_text(runtime)
assert 'Process: com.stillos.launcher' not in runtime,runtime
print('PASS: home routing, launcher navigation, focus timer, planner, strict mode and cooldown cancellation',flush=True)
