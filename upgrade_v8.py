from pathlib import Path
b=Path('StillOS/app/src/main/java/com/stillos/launcher')
p=b/'MainActivity.java';s=p.read_text()
def sub(a,c):
 global s
 assert a in s,a
 s=s.replace(a,c,1)
# A plain View with wrap_content consumes the full remaining row height. Use zero-height grid slots.
sub('if(i+j>=items.size()){weight(r,new View(this));continue;}','if(i+j>=items.size()){r.addView(new View(this),new LinearLayout.LayoutParams(0,0,1));continue;}')
# Permission screens must reflect the user's changes on return.
sub('screen.equals("analytics")||((screen.equals("home")','screen.equals("analytics")||screen.equals("notifications")||((screen.equals("home")')
# Add explicit Android adaptive monochrome glyph support with API 31 fallback.
sub('image.setImageDrawable(a.icon);ColorMatrix m=new ColorMatrix();m.setSaturation(0);if(store.p.getBoolean("mono",true))image.setColorFilter(new ColorMatrixColorFilter(m));','applyAppIcon(image,a);')
sub('iv.setImageDrawable(a.icon);if(store.p.getBoolean("mono",true)){ColorMatrix gray=new ColorMatrix();gray.setSaturation(0);iv.setColorFilter(new ColorMatrixColorFilter(gray));}','applyAppIcon(iv,a);')
# Revoke the active access session immediately from home.
sub('else if(screen.equals("home"))countdown.setText(store.grantRemaining()>0?"Access ends in "+duration(store.grantRemaining()):"");','else if(screen.equals("home"))updateGrantLabel();')
sub('countdown=text("",12,MINT);countdown.setGravity(Gravity.CENTER);add(body,countdown,0);','countdown=bold("",12,MINT);countdown.setGravity(Gravity.CENTER);countdown.setMinHeight(dp(44));countdown.setBackground(bg(0xe824292e,18));touch(countdown,()->{store.endGrant();updateGrantLabel();toast("Temporary access ended");});add(body,countdown,0);updateGrantLabel();')
sub('add(body,text("Stay focused. Stay steady.",14,0xff252a30),0);','add(body,text("Stay focused. Stay steady.",14,0xff252a30),0);')
# Improve visual treatment of true zero data.
sub('c.drawRoundRect(x,top,right,base,dp(4),dp(4),p);p.setColor(MUTED);','if(values[i]>0)c.drawRoundRect(x,top,right,base,dp(4),dp(4),p);p.setColor(MUTED);')
# Clearly distinguish configured vs active notifications.
sub('access&&on?"Filtering enabled":"Filtering off"','access&&on?(store.strict()||store.restrictedNow()?"Filtering active":"Filtering ready"):"Filtering off"')
sub('TextView version=text("06 / STILL"','TextView version=text("08 / STILL"')
# Keep motion outside hit targets; scroll and layout use natural Android mechanics.
sub('body.setAlpha(.78f);body.setTranslationY(dp(screen.equals("library")?20:8));body.animate().alpha(1f).translationY(0f).setDuration(280)','body.setAlpha(.80f);body.setTranslationY(0f);body.animate().alpha(1f).setDuration(220)')
i=s.rfind('}')
s=s[:i]+'''    void applyAppIcon(ImageView v,App a){Drawable d=a.icon;if(store.p.getBoolean("mono",true)){if(android.os.Build.VERSION.SDK_INT>=33&&d instanceof AdaptiveIconDrawable){Drawable mono=((AdaptiveIconDrawable)d).getMonochrome();if(mono!=null){Drawable.ConstantState cs=mono.getConstantState();Drawable icon=cs==null?mono.mutate():cs.newDrawable().mutate();icon.setTint(SILVER);v.setImageDrawable(icon);return;}}ColorMatrix m=new ColorMatrix();m.setSaturation(0);v.setColorFilter(new ColorMatrixColorFilter(m));}v.setImageDrawable(d);}
    void updateGrantLabel(){if(countdown==null||!screen.equals("home"))return;long left=store.grantRemaining();countdown.setVisibility(left>0?View.VISIBLE:View.GONE);if(left>0)countdown.setText("Access ends in "+duration(left)+"  ·  End now");}
'''+s[i:];p.write_text(s)
p=b/'Store.java';s=p.read_text().replace('long grantRemaining(){','void endGrant(){p.edit().remove("grantPkg").remove("grantEnd").apply();} long grantRemaining(){');p.write_text(s)
g=Path('StillOS/app/build.gradle');g.write_text(g.read_text().replace("versionCode 7; versionName '0.7.0'","versionCode 8; versionName '0.8.0'"))
print("PASS: grid slot layout and active session controls updated")
