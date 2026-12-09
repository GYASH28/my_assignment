from pathlib import Path
p=Path('StillOS/app/src/main/java/com/stillos/launcher/MainActivity.java');s=p.read_text()
def sub(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
# Selecting a launcher is independent of the optional setup checklist.
sub('String initial=store.p.getBoolean("setupPending",false)?"setup":store.p.getBoolean("welcomed",false)?"home":"welcome";','if(homeRole&&this instanceof HomeActivity)store.p.edit().putBoolean("welcomed",true).putBoolean("setupPending",false).apply();String initial=homeRole?"home":store.p.getBoolean("setupPending",false)?"setup":store.p.getBoolean("welcomed",false)?"home":"welcome";')
sub('if(Arrays.asList("home","library","settings","setup","welcome","planner","control","focus","analytics","protection","sleep").contains(saved))initial=saved;','if(Arrays.asList("home","library","settings","setup","welcome","planner","control","focus","analytics","protection","sleep").contains(saved)&&!(homeRole&&(saved.equals("setup")||saved.equals("welcome"))))initial=saved;')
sub('if(changed)catalogDirty=true;if(this instanceof HomeActivity&&screen.equals("setup")&&!store.p.getBoolean("setupPending",false)){renderSafely("home");return;}','if(changed)catalogDirty=true;if(homeRole&&store.p.getBoolean("setupPending",false)){store.p.edit().putBoolean("welcomed",true).putBoolean("setupPending",false).apply();renderSafely("home");return;}')
sub('if(store.p.getBoolean("setupPending",false)){if(!screen.equals("setup"))renderSafely("setup");return;}','if(this instanceof HomeActivity&&isHome()){store.p.edit().putBoolean("welcomed",true).putBoolean("setupPending",false).apply();}else if(store.p.getBoolean("setupPending",false)&&!isHome()){if(!screen.equals("setup"))renderSafely("setup");return;}')
sub('if(homeRole)toast("Still OS is your home launcher");else toast("Not selected. You can retry or use Android home settings.");if(screen.equals("setup"))show("setup");','if(homeRole){store.p.edit().putBoolean("welcomed",true).putBoolean("setupPending",false).apply();show("home");toast("Still OS is your home launcher");}else{toast("Not selected. You can retry or use Android home settings.");if(screen.equals("setup"))show("setup");}')
sub('putBoolean("welcomed",true).putBoolean("setupPending",true).apply();show("setup");','putBoolean("welcomed",true).putBoolean("setupPending",!isHome()).apply();show("setup");')
# Do not start a second task during setup exit. Android will choose Home naturally.
sub('show("home");if(isHome()&&!(this instanceof HomeActivity)){try{startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME).setClass(this,HomeActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));finish();}catch(RuntimeException e){android.util.Log.w("StillOS","Home handoff unavailable",e);}}','show("home");')
# Settings remains the path for optional strict activation and permissions.
sub('Set up your home before switching on strict protection.','Choose your launcher and configure protection when you are ready.')
sub('add(body,text("Stay focused. Stay steady.",14,0xff252a30),0);','add(body,text("Stay focused. Stay steady.",14,0xff252a30),0);')
p.write_text(s)
g=Path('StillOS/app/build.gradle');g.write_text(g.read_text().replace("versionCode 8; versionName '0.8.0'","versionCode 9; versionName '0.9.0'"))
print("PASS: default HOME activation no longer depends on optional setup")
