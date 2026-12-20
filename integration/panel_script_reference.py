"""Reference: panel script integrated into src/theme_studio/ts07.py."""
import json

def panel_script(top,dock,major=6):
    if major not in (5,6): raise ValueError('Unsupported Plasma')
    specs=[]
    if top: specs.append(['top',30,['org.kde.plasma.kickoff','org.kde.plasma.appmenu','org.kde.plasma.panelspacer','org.kde.plasma.systemtray','org.kde.plasma.digitalclock'],'left'])
    if dock: specs.append(['bottom',52,['org.kde.plasma.icontasks'],'center'])
    return 'var specs='+json.dumps(specs)+'; var major='+str(major)+';\n'+'''if(screenCount!==1) throw Error("LFS: one monitor required for panel changes");
function owned(p,edge){p.currentConfigGroup=["LinuxFoxSage"]; return p.readConfig("PanelRole","")===edge;}
for(var i=0;i<specs.length;i++) for(var j=0;j<specs[i][2].length;j++)
 if(knownWidgetTypes.indexOf(specs[i][2][j])<0) throw Error("Missing widget "+specs[i][2][j]);
var original=panels(), created=[];
for(var i=0;i<specs.length;i++){
 var edge=specs[i][0], widgets=specs[i][2], p=null;
 for(var j=0;j<original.length;j++) if(owned(original[j],edge) && original[j].location===edge){p=original[j];break;}
 if(p===null){p=new Panel; p.currentConfigGroup=["LinuxFoxSage"]; p.writeConfig("PanelRole",edge); p.location=edge;}
 p.height=specs[i][1]; p.alignment=specs[i][3]; p.hiding="none";
 if(edge==="bottom"){
  if(major===6 && typeof p.lengthMode!=="undefined") p.lengthMode="fit";
  else if(scriptingVersion>=7){p.minimumLength=240;p.maximumLength=600;}else{p.length=500;}
  if(major===6 && typeof p.floating!=="undefined")p.floating=true;
  p.hiding=major===6?"dodgewindows":"autohide";
 }else if(major===6 && typeof p.lengthMode!=="undefined") p.lengthMode="fill";
 for(var j=0;j<widgets.length;j++){
  if(p.widgets(widgets[j]).length===0 && !p.addWidget(widgets[j])) throw Error("Cannot add "+widgets[j]);
  if(p.widgets(widgets[j]).length===0) throw Error("Widget not confirmed "+widgets[j]);
 }
 created.push(p.id);
}
for(var i=0;i<original.length;i++) for(var j=0;j<specs.length;j++)
 if(original[i].location===specs[j][0] && created.indexOf(original[i].id)<0) original[i].hiding="autohide";
for(var i=0;i<specs.length;i++) print("LFS_OK_"+specs[i][0]);
'''
