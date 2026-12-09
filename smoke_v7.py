import subprocess as s,time,re,pathlib,xml.etree.ElementTree as ET
out=pathlib.Path('evidence');out.mkdir(exist_ok=True)
pkg='com.stillos.launcher'
def adb(*args):return s.check_output(['adb',*args],stderr=s.STDOUT).decode(errors='replace')
def ui():
 adb('shell','uiautomator','dump','/sdcard/ui.xml')
 return ET.fromstring(adb('shell','cat','/sdcard/ui.xml'))
def find(label,root=None):
 if root is None:root=ui()
 label=label.casefold()
 nodes=[n for n in root.iter('node') if label in [(n.get('text') or '').casefold(),(n.get('content-desc') or '').casefold()]]
 return next((n for n in nodes if n.get('clickable')=='true'),nodes[0] if nodes else None)
def capture(name):
 try:
  (out/(name+'.xml')).write_text(ET.tostring(ui(),encoding='unicode'))
  (out/(name+'.png')).write_bytes(s.check_output(['adb','exec-out','screencap','-p']))
 except Exception as e:print('capture failed:',e,flush=True)
def check(label):
 for _ in range(5):
  if find(label) is not None:
   print('PASS:',label,flush=True);return
  time.sleep(.5)
 raise AssertionError('Missing '+label+'; visible='+str([(n.get('package'),n.get('text'),n.get('content-desc')) for n in ui().iter('node') if n.get('text') or n.get('content-desc')]))
def click(n):
 a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds')))
 adb('shell','input','tap',str((a+c)//2),str((b+d)//2));time.sleep(1.2)
def tap(label):
 for _ in range(4):
  n=find(label)
  if n is not None:click(n);return
  adb('shell','input','swipe','500','1700','500','700','350')
 raise AssertionError('Cannot tap '+label)
def resolved():
 return pkg in adb('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.HOME')
def start():
 print(adb('shell','am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',pkg+'/.MainActivity'),flush=True);time.sleep(2)
def navigate(label,expected):
 tap('Navigate to '+label);check(expected)
try:
 adb('shell','input','keyevent','82')
 adb('shell','am','force-stop','com.google.android.apps.nexuslauncher')
 adb('logcat','-c')
 start();capture('01-welcome');check('Set up Still OS')
 tap('Set up Still OS');check('Set as default launcher');capture('02-setup')
 tap('Set as default launcher');time.sleep(1.5);capture('03-home-selector')
 n=find('Still OS')
 if n is not None:click(n)
 for label in ('Set as default','Set default','Always','OK'):
  n=find(label)
  if n is not None:click(n);break
 manual=resolved()
 if not manual:
  adb('shell','cmd','role','add-role-holder','android.app.role.HOME',pkg);time.sleep(1)
 assert resolved(),'Home role not held'
 (out/'role.txt').write_text('UI selection succeeded: '+str(manual)+'\n'+adb('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.HOME'))
 print('PASS: Home role; user interface selection='+str(manual),flush=True)
 start();tap('Use launcher without finishing');time.sleep(2);check('Navigate to Apps')
 adb('shell','input','keyevent','KEYCODE_HOME');time.sleep(1.5)
 capture('04-home');check('Navigate to Apps')
 navigate('Apps','App Library');capture('05-library')
 tap('Manage');check('Organize apps');capture('06-manage')
 navigate('Home','Navigate to Apps')
 navigate('Focus','Control center');capture('07-control')
 tap('Daily focus schedule');check('Daily focus');tap('Turn schedule on');check('Turn schedule off');capture('07a-schedule');tap('Turn schedule off');tap('Back to focus');check('Control center')
 tap('Deep focus');check('Focus session');capture('08-focus')
 tap('Start focus  ·  25 min');check('End session');capture('09-running-focus')
 tap('End session');check('Confirm end session');tap('Confirm end session');check('Start focus  ·  25 min')
 navigate('Plan','Today');capture('10-planner')
 tap('Add task  +');check('New task')
 tap('Task name');adb('shell','input','text','QA%sTask');tap('Save');check('QA Task')
 capture('11-task')
 navigate('Settings','Settings');tap('Notification filtering');check('Notifications');capture('11a-notifications');navigate('Settings','Settings');tap('Restrictions and cooldown');check('Protection')
 tap('Enable strict mode');tap('Request to disable strict mode');check('Start 24-hour cooldown');tap('Start 24-hour cooldown');check('CHANGE REQUEST PENDING');capture('12-cooldown')
 tap('Cancel request');check('Request to disable strict mode')
 adb('shell','input','keyevent','KEYCODE_HOME');time.sleep(1.5);check('Navigate to Apps')
 adb('shell','am','force-stop',pkg);start();check('Navigate to Apps');capture('13-relaunch')
 navigate('Plan','Today');check('QA Task')
 print('PASS: startup, home role, navigation, focus, task persistence, cooldown and restart',flush=True)
finally:
 capture('last-screen')
 runtime=adb('logcat','-d','-s','AndroidRuntime:E','StillOS:E');(out/'runtime.log').write_text(runtime);print(runtime,flush=True)
 if 'Process: '+pkg in runtime or 'Screen failure:' in runtime:raise AssertionError('App runtime failure')
