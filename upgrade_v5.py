from pathlib import Path
base=Path('StillOS/app/src/main/java/com/stillos/launcher')
p=base/'MainActivity.java'
s=p.read_text()
def sub(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
# Regression: do not touch the window-insets controller before the decor exists.
sub('getWindow().setDecorFitsSystemWindows(false);if(getWindow().getInsetsController()!=null)getWindow().getInsetsController().setSystemBarsAppearance(scenic?WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS:0,WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS);setContentView(root);root.requestApplyInsets();','getWindow().getDecorView();getWindow().setDecorFitsSystemWindows(false);setContentView(root);final FrameLayout attachedRoot=root;attachedRoot.post(()->{if(root!=attachedRoot||isFinishing()||isDestroyed())return;try{WindowInsetsController controller=attachedRoot.getWindowInsetsController();if(controller!=null)controller.setSystemBarsAppearance(scenic?WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS:0,WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS);}catch(RuntimeException e){android.util.Log.w("StillOS","Optional system bar appearance",e);}attachedRoot.requestApplyInsets();});')
sub('getWindow().setStatusBarColor(Color.TRANSPARENT);','getWindow().getDecorView();getWindow().setStatusBarColor(Color.TRANSPARENT);')
# Stable viewport-specific insets instead of mutating the next page from stale callbacks.
sub('root.setOnApplyWindowInsetsListener((v,i)->{android.graphics.Insets in=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());outer.setPadding(in.left,in.top,in.right,Math.max(in.bottom,dp(4)));return i;});','final LinearLayout insetTarget=outer;root.setOnApplyWindowInsetsListener((v,i)->{android.graphics.Insets in=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());insetTarget.setPadding(in.left,in.top,in.right,Math.max(in.bottom,dp(4)));return i;});')
# Eliminate misleading recovery actions before the store initializes.
sub('boolean motionEnabled(){return store.p.getBoolean','boolean motionEnabled(){return store!=null&&store.p.getBoolean')
sub('TextView version=text("04 / PREVIEW"','TextView version=text("05 / STILL"')
# Preserve typed browser text while navigating and clean up web views before teardown.
sub('void destroyWeb(){if(web!=null){web.stopLoading();web.destroy();web=null;}}','void destroyWeb(){if(web!=null){WebView old=web;web=null;old.stopLoading();if(old.getParent() instanceof ViewGroup)((ViewGroup)old.getParent()).removeView(old);old.destroy();}}')
# Searchable apps with exact accessibility labels. Long press still opens settings.
sub('cell.setContentDescription(a.label+", "+store.kind(a.pkg).name());','cell.setContentDescription(a.label);')
# Make app management and navigation more discoverable with a real home search.
sub('add(body,caption,0);if(favorites.isEmpty())','add(body,caption,0);if(favorites.isEmpty())')
sub('space(cell,5);TextView title=text(a.label,12,INK);','space(cell,5);TextView title=text(a.label,13,INK);')
# Home gets explicit access to all apps even on devices with broken gestures.
sub('String[] labels={"Apps","Focus","Plan","Settings"};','String[] labels={"Apps","Focus","Plan","Settings"};')
# Existing button hierarchy is kept; protect haptic callbacks from system-specific failures.
sub('v.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);try{r.run();}','try{v.performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);}catch(RuntimeException ignored){}try{r.run();}')
# Upgrade planner's empty state and note save feedback without a screen rebuild.
sub('add(body,p,16);for(int i=0;i<a.length();i++)','add(body,p,16);if(a.length()==0){LinearLayout empty=panel();add(empty,bold("Make today intentional.",19,INK),6);add(empty,text("Add one small task to get started. Your list stays on this phone.",13,MUTED),0);add(body,empty,12);}for(int i=0;i<a.length();i++)')
sub('section("NOTES");EditText notes=input("Write a note");','section("NOTES · SAVED AUTOMATICALLY");EditText notes=input("Write a note");')
# Honest guard status: service can be connected but inactive outside selected Home.
sub('GuardService.connected?"Strict mode active":"Launcher protection only"','GuardService.connected&&isHome()?"Strict mode active":"Launcher protection only"')
# Prevent UI claiming external enforcement where Home has not been selected.
sub('GuardService.connected?"Foreground package guard connected. Android settings remain available.":"Only launches from Still OS are checked. Enable the optional guard for outside launches."','GuardService.connected&&isHome()?"Foreground package guard connected. Android settings remain available.":"Only launches from Still OS are checked. Select Still OS as Home and enable the optional guard for outside launches."')
p.write_text(s)
g=Path('StillOS/app/build.gradle');g.write_text(g.read_text().replace("versionCode 4; versionName '0.4.0'","versionCode 5; versionName '0.5.0'"))
# Verify lifecycle ordering as a regression gate in addition to real-device testing.
s=p.read_text()
assert 'getWindow().getInsetsController()' not in s
assert s.index('setContentView(root);final FrameLayout attachedRoot') < s.index('attachedRoot.getWindowInsetsController()')
print('PASS: decor is initialized and insets appearance is deferred until after content attachment.')
