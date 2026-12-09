import subprocess as s, time, re, pathlib, xml.etree.ElementTree as ET
out=pathlib.Path('evidence'); out.mkdir(exist_ok=True)
def adb(*args):
    return s.check_output(['adb',*args],stderr=s.STDOUT).decode(errors='replace')
def ui():
    adb('shell','uiautomator','dump','/sdcard/stillos.xml')
    return ET.fromstring(adb('shell','cat','/sdcard/stillos.xml'))
def find(label):
    for n in ui().iter('node'):
        if n.get('text')==label or n.get('content-desc')==label:
            return n
    return None
def tap(label):
    for _ in range(3):
        n=find(label)
        if n is not None:
            a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds')))
            adb('shell','input','tap',str((a+c)//2),str((b+d)//2))
            time.sleep(1)
            return
        time.sleep(1)
    raise AssertionError('Missing control: '+label)
def check(label):
    assert find(label) is not None, 'Missing text: '+label
    print('PASS:',label,flush=True)
def capture(name):
    root=ui()
    (out/(name+'.xml')).write_text(ET.tostring(root,encoding='unicode'))
    (out/(name+'.png')).write_bytes(s.check_output(['adb','exec-out','screencap','-p']))
capture('01-welcome')
tap('Explore without enabling protection')
check('Strict mode · Launcher only')
capture('02-home')
tap('Apps')
check('App Library')
capture('03-library')
tap('Plan')
check('Today')
tap('Add task  +')
tap('Task name')
adb('shell','input','text','QA%sTask')
tap('Save')
check('QA Task')
capture('04-planner')
adb('shell','am','force-stop','com.stillos.launcher')
adb('shell','am','start','-W','-n','com.stillos.launcher/.MainActivity')
time.sleep(1)
tap('Plan')
check('QA Task')
tap('Home')
tap('Strict mode · Launcher only')
check('Protection')
tap('Request to disable strict mode')
tap('Request')
check('CHANGE REQUEST PENDING')
capture('05-cooldown')
tap('Cancel request')
check('Strict mode active')
capture('06-protection')
print('PASS: UI navigation, task persistence, cooldown request and cancellation',flush=True)
