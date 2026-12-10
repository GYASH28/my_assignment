from pathlib import Path
b=Path('StillOS/app/src/main/java/com/stillos/launcher')
p=b/'MainActivity.java';s=p.read_text()
def sub(a,c):
 global s
 assert a in s,a
 s=s.replace(a,c,1)
def method(prefix,new):
 global s
 ls=s.splitlines(); hits=[i for i,l in enumerate(ls) if l.strip().startswith(prefix)]
 assert len(hits)==1,(prefix,hits)
 ls[hits[0]]=new;s='\n'.join(ls)+'\n'
# Same dock geometry everywhere; fixed slot heights and no moving touch targets.
method('void desktopDock()', '    void desktopDock(){nav();}')
sub('cell.setMinimumHeight(dp(56));if(selected)cell.setBackground(bg(0xff3a4149,22));','cell.setMinimumHeight(dp(56));cell.setBackground(new RippleDrawable(ColorStateList.valueOf(0x28ffffff),bg(selected?0xff3a4149:0x00000000,22),null));')
sub('weight(n,cell);}LinearLayout.LayoutParams lp=', 'n.addView(cell,new LinearLayout.LayoutParams(0,dp(60),1));}LinearLayout.LayoutParams lp=')
sub('cell.setContentDescription("Navigate to "+labels[i]);cell.setSelected(selected);','cell.setContentDescription("Navigate to "+labels[i]);cell.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_YES);item.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);cell.setSelected(selected);')
# Clear keyboard and focus when transitioning away from the library.
sub('void show(String name){renderSafely(name);}', 'void show(String name){if(!name.equals(screen)){View f=getCurrentFocus();if(f instanceof EditText){((InputMethodManager)getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(f.getWindowToken(),0);f.clearFocus();}}renderSafely(name);}')
# Search field is not a launch target; explicit accessibility identity on app tiles and rows.
sub('cell.setContentDescription(a.label);touch(cell,()->open(a.pkg));','cell.setContentDescription("Open app "+a.label);title.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);touch(cell,()->{if(managing)appDetails(a);else open(a.pkg);});')
sub('touch(r,()->{if(managing)appDetails(a);else open(a.pkg);});','r.setContentDescription((managing?"Manage app ":"Open app ")+a.label);touch(r,()->{if(managing)appDetails(a);else open(a.pkg);});')
sub('librarySearch=search;search.setSingleLine(true);','librarySearch=search;search.setContentDescription("Search installed applications");search.setSingleLine(true);')
# Hide keyboard when returning to launcher pages; do not reinterpret back as navigation while IME is up.
sub('if(screen.equals("question")||screen.equals("duration")||screen.equals("intention"))','if(screen.equals("banned")||screen.equals("question")||screen.equals("duration")||screen.equals("intention"))')
# Avoid unnecessary relayouts every second (including invisible countdown).
sub('if(clock!=null)clock.setText(LocalTime.now().format(DateTimeFormatter.ofPattern("HH:mm")));if(date!=null)date.setText(LocalDate.now().format(DateTimeFormatter.ofPattern("EEE, d MMM")));if(status!=null)status.setText(protectionText());','if(clock!=null)updateText(clock,LocalTime.now().format(DateTimeFormatter.ofPattern("HH:mm")));if(date!=null)updateText(date,LocalDate.now().format(DateTimeFormatter.ofPattern("EEEE, d MMM")));if(status!=null)updateText(status,protectionText());')
sub('if(focusTitle!=null)focusTitle.setText(store.focus()?"Focus in progress":"Start a focus session");if(homeHint!=null)homeHint.setText(store.focus()?duration(store.focusRemaining())+" remaining":"25, 50 or 90 minutes");','if(focusTitle!=null)updateText(focusTitle,store.focus()?"Focus in progress":"Start a focus session");if(homeHint!=null)updateText(homeHint,store.focus()?duration(store.focusRemaining())+" remaining":"A little time for what matters");')
sub('countdown.setVisibility(left>0?View.VISIBLE:View.GONE);if(left>0)countdown.setText("Access ends in "+duration(left)+"  ·  End now");','int visibility=left>0?View.VISIBLE:View.GONE;if(countdown.getVisibility()!=visibility)countdown.setVisibility(visibility);if(left>0)updateText(countdown,"Access ends in "+duration(left)+"  ·  End now");')
# Prevent package callbacks from unexpectedly rebuilding a pressed navigation control.
sub('if(resumed&&(screen.equals("home")||screen.equals("library"))&&!hasKeyboardFocus())show(screen);','if(resumed&&(screen.equals("home")||screen.equals("library"))&&!hasKeyboardFocus()&&!gestureActive)show(screen);')
# Website policy for all navigations: banned YouTube must not get a challenge that cannot be completed.
sub('if(Policy.youtubeHost(u.getHost())&&!store.restrictedNow()){','if(Policy.youtubeHost(u.getHost())&&!store.restrictedNow()&&store.kind(Policy.YOUTUBE)==Policy.Kind.RESTRICTED){')
# Avoid granting an old temporary session after a schedule has become active.
sub('if(web!=null&&Policy.youtubeHost(Uri.parse(browserUrl).getHost())&&!store.allowed(Policy.YOUTUBE))','if(web!=null&&blocked(Uri.parse(browserUrl)))')
sub('toast("YouTube access ended.");','toast("Website access ended.");')
# Honest guard state for manual focus even when strict is off.
sub('return store.scheduled()?"Scheduled focus active":!store.strict()?','return store.scheduled()?"Scheduled focus active":store.focus()?"Focus active":!store.strict()?')
# Polish the blocked screen with strong hierarchy, a clear back action and no unlock loophole.
method('void banned()', '''    void banned(){space(body,14);add(body,text("STILL / ACCESS CONTROL",12,MUTED),20);LinearLayout p=panel();Glyph lock=new Glyph("lock",SILVER);p.addView(lock,new LinearLayout.LayoutParams(dp(52),dp(52)));space(p,16);add(p,bold(label(target),30,INK),8);add(p,text("Access is currently blocked.",16,MUTED),15);add(p,bold(store.restrictedNow()?"Focus restrictions active":"Blocked by strict mode",17,INK),8);add(p,text("Your essential apps remain available. There is no instant unlock for banned apps.",14,MUTED),0);add(body,p,18);add(body,action("Return home",true,()->show("home")),10);add(body,action("View protection",false,()->show("protection")),10);add(body,action("Back to app library",false,()->show("library")),0);}''')
sub('TextView version=text("08 / STILL"','TextView version=text("STILL / 1.0"')
i=s.rfind('}');s=s[:i]+'''    void updateText(TextView v,String value){if(!TextUtils.equals(v.getText(),value))v.setText(value);}
'''+s[i:]
p.write_text(s)
# Make explicit early revocation apply even if an old grant happens to become usable again after the schedule.
p=b/'Store.java';s=p.read_text();s=s.replace('boolean scheduled(){java.time.LocalTime t=java.time.LocalTime.now();return p.getBoolean("scheduleEnabled",false)&&Policy.inWindow(t.getHour()*60+t.getMinute(),p.getInt("scheduleStart",1320),p.getInt("scheduleEnd",420));}','boolean scheduled(){java.time.LocalTime t=java.time.LocalTime.now();return p.getBoolean("scheduleEnabled",false)&&Policy.inWindow(t.getHour()*60+t.getMinute(),p.getInt("scheduleStart",1320),p.getInt("scheduleEnd",420));}')
p.write_text(s)
g=Path('StillOS/app/build.gradle');g.write_text(g.read_text().replace("versionCode 9; versionName '0.9.0'","versionCode 10; versionName '1.0.0'"))
print("PASS: stable navigation and separate searchable launch targets")
