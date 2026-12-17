// M-VAVE FM-1 | mm. X=0 at the center, Y=0 at the keys, +Y toward the ports.
// Z=0 at the bottom rim without feet. Each exported part rests on Z=0.
part = "assembly"; // [assembly,exploded,top,base,foot,layout]

/* [Shell] */
width = 161.5;
depth = 96.5;
height = 18.7;
corner = 9;
wall = 1.7;
face = 1.9;
floor_t = 2.2; // Interior floor height above the rim
dish = 0.85; // Depth of the recessed underside
seam = 3.2; // Shell split height
fit = 0.22; // Rim clearance per side
gap = 0.25; // Additional opening clearance per side
/* [PCB and screws] */
pcb_z = 10.5; // PCB underside height
pcb_t = 1.6;
pcb_w = 156.5;
pcb_d = 91.2;
pcb_y = 48.25;
mounts = [[-74,44.1],[0,44.1],[74,44.1],[-74,89.3],[2.3,89.3],[74,89.3]];
pilot = 1.65; // Upper shell pilot diameter
through = 2.5;
head = 4.8;
head_depth = 2.55;
post_d = 4.5;
base_post_d = 6.8;
front_clips = true;
/* [Battery] */
battery = [38.4,30,64,40,7.5]; // X, Y, width, depth and height including the wrapper
battery_guides = true;
battery_gap = 0.6; // Guide clearance per side
tape = 0.25; // Tape thickness under the pack
/* [Front panel] */
knobs = [[-67.3,81.3],[-50.1,81.3],[-67.3,64.3],[-50.1,64.3],[10.3,81.3],[28.5,81.3],[46.8,81.3],[65,81.3]];
knob_d = 8.1; // Before clearance
// X, Y, width, depth, corner radius
keys = [0.1,23.6,149.8,35.6,6];
oct = [-58.9,50.9,25.1,8,1.6];
pads = [37.8,58.5,64.8,22.8,2.8];
glass = [-19.9,70.1,38.4,38.5,5.1];
glass_seat = 0.85; // Lens recess depth, 0 for a through opening
screen_d = 31; // Square window width under the lens
/* [Rear ports] */
// X, Z from rim, width, height, radius
audio = [-5.7,9.4,5.8,5.8,2.9];
midi = [-18.4,9.4,5.8,5.8,2.9];
usb = [-31.3,9.5,10,4.3,2.1];
power = [-44.8,9.5,8,5,2.5];
led = [-51.6,9.5,1.5,1.5,0.75];
/* [Base] */
feet = [[-67.8,14.1],[67.8,14.1],[-67.0,82.0],[67.0,82.0]];
foot_d = 13.6; // TPU foot diameter before clearance in the recess
foot_seat = 1.0; // Recess depth for optional feet
foot_h = 2.9; // Installed foot height below the rim
foot_tape = 0.15; // Thickness of the adhesive layer
speaker = [-57.9,34];
speaker_d = 31.6; // Basket diameter
speaker_h = 7; // Height for clearance checks
speaker_rise = 0.9; // Rim support above the floor
grille_d = 26.6;
lug = [10.5,13.2]; // Offset from speaker center to mounting ear
lug_pilot = 1.5;
speaker_mount = true;
/* [Hidden] */
$fn=72;
e=0.02;
pcb_top=pcb_z+pcb_t;
lip=1.15;
lip_h=1.45;
foot_chamfer=0.8;
foot_print_h=foot_h+foot_seat-foot_tape;
controls=[keys,oct,pads,glass];
ports=[audio,midi,usb,power,led];
function clearance(p,b) = norm([max(0,abs(p.x-b[0])-b[2]/2+b[4]),max(0,abs(p.y-b[1])-b[3]/2+b[4])])-b[4];

assert(fit>=0.1 && fit<=0.3 && gap>=0 && gap<=0.6);
assert(wall>=1.4 && corner>wall+fit+lip && 2*corner<min(width,depth));
assert(foot_d>2*foot_chamfer && foot_h>0 && foot_tape>=0 && foot_print_h>foot_chamfer);
assert(foot_seat>=0 && floor_t-foot_seat>=1 && seam>=floor_t+0.9);
assert(dish>=0 && floor_t-dish>=1.15 && head_depth>=dish+1.4);
assert(pcb_z>head_depth+1.5 && pcb_top<height-face-2 && pcb_t>0);
assert(width>=pcb_w+2*wall && pcb_y-pcb_d/2>wall && pcb_y+pcb_d/2<depth-wall,"PCB vs walls");
assert(glass_seat>=0 && face-glass_seat>=0.8 && screen_d<min(glass[2],glass[3])-2);
assert(pilot>0 && pilot<through && through<head && head+1.4<=base_post_d && post_d>pilot+1.6);
assert(len(mounts)==6 && len(knobs)==8);
assert(grille_d>20 && grille_d<speaker_d-2 && lug_pilot>0 && lug_pilot<=2);
assert(speaker_rise>=0.5 && speaker_h>0 && battery[4]>0);
assert(battery_gap>=0.3 && tape>=0 && pcb_z-battery[4]-floor_t-tape>=0.3,"Battery vs floor");
assert(!speaker_mount || floor_t+speaker_rise+speaker_h<pcb_z,"Speaker vs PCB");
for(p=mounts){
    assert(abs(p.x)+post_d/2<pcb_w/2 && abs(p.y-pcb_y)+post_d/2<pcb_d/2,"Post outside PCB");
    for(b=controls) assert(clearance(p,b)>post_d/2+gap,str("Post vs panel ",p));
    for(q=feet) assert(norm(p-q)>head/2+foot_d/2+gap,str("Screw vs foot ",p));
    assert(!speaker_mount || norm(p-speaker)>speaker_d/2+gap+head/2+0.45,"Speaker vs screw");
    assert(clearance(p,[battery.x,battery.y,battery[2],battery[3],0])>head/2+battery_gap+0.45,"Battery vs screw");
}
for(b=controls) assert(abs(b.x)+b[2]/2+gap<width/2-wall && abs(b.y-depth/2)+b[3]/2+gap<depth/2-wall);
for(p=knobs) for(b=controls) assert(clearance(p,b)>knob_d/2+2*gap);
for(b=ports) assert(abs(b.x)+b[2]/2+gap<width/2-corner &&
    b.y-b[3]/2-gap>seam+0.8 && b.y+b[3]/2+gap<height-face-0.8,"Port outside rear wall");
echo("FM-1 mm", [width,depth,height],"PCB Z", [pcb_z,pcb_top],"Battery space",pcb_z-floor_t,"Fit",fit);

// Rounded profile including circular openings.
module rr(w,d,r) {
    assert(r>0 && 2*r<=min(w,d)+0.001);
    hull() for(x=[-1,1],y=[-1,1]) translate([x*(w/2-r),y*(d/2-r)])circle(r=r);
}
module cut(b,extra=gap) {
    translate([b.x,b.y]) rr(b[2]+2*extra,b[3]+2*extra,b[4]+extra);
}
module shape(inset) {
    translate([0,depth/2]) rr(width-2*inset,depth-2*inset,corner-inset);
}
module band(inset,z,h) {
    translate([0,0,z]) linear_extrude(h) shape(inset);
}
module ring(inset,t,z,h) {
    translate([0,0,z]) linear_extrude(h) difference(){shape(inset);shape(inset+t);}
}
module pin(p,d,z,h) {translate([p.x,p.y,z]) cylinder(d=d,h=h);}
module outer(z0,z1,bevel0,bevel1) {
    hull(){
        band(bevel0,z0,e);
        band(0,z0+bevel0,e);
        band(0,z1-bevel1-e,e);
        band(bevel1,z1-e,e);
    }
}
module panel_cuts(){
    translate([0,0,height-face-e]) linear_extrude(face+2*e) {
        for(b=[keys,oct,pads])cut(b);
        if(glass_seat==0)cut(glass);
        else translate([glass.x,glass.y])rr(screen_d,screen_d,1.5);
        for(p=knobs)translate(p)circle(d=knob_d+2*gap);
    }
    if(glass_seat>0)translate([0,0,height-glass_seat])linear_extrude(glass_seat+e)cut(glass);
}
module port_cuts(){
    translate([0,depth+e,0])rotate([90,0,0])linear_extrude(wall+2*e)
        for(b=ports)cut(b);
}
// Matching front catches engage along the keyboard edge.
module catches(slack) {
    for(x=[-51,-15,15,51])translate([x,wall, seam+lip_h-0.7])
        rotate([90,0,90])linear_extrude(10+2*slack,center=true)
            offset(delta=slack)polygon([[-0.55,-0.5],[fit+0.3,-0.5],[fit+0.3,0.7],[fit,0.7],[-0.55,0]]);
}
module top() {
    difference(){
        union(){
            difference(){
                outer(seam,height,0.25,0.85);
                band(wall,seam-e,height-face-seam+e);
                panel_cuts();
            }
            for(p=mounts)pin(p,post_d,pcb_top,height-face-pcb_top+e);
        }
        for(p=mounts)pin(p,pilot,pcb_top-e,height-1-pcb_top+e);
        port_cuts();
        if(front_clips)catches(fit);
    }
}
// Four concentric rows of vents with six radial ribs.
module grille(){
    translate(speaker) scale(grille_d/26.6) difference(){
        union()for(r=[4.3,7.3,10.3,13.3])difference(){circle(r=r);circle(r=r-1.6);}
        for(a=[0:60:300])rotate(a)translate([0,-0.8])square([15,1.6]);
    }
    translate(speaker)circle(d=1.8);
}
module holder(){
    // The basket rim and screw tabs sit at the same height.
    difference(){
        pin(speaker,speaker_d+2*gap+1.6,floor_t-e,speaker_rise+e);
        pin(speaker,grille_d+1,floor_t-2*e,speaker_rise+3*e);
    }
    // Split the ring for the mounting ears and wire.
    translate([speaker.x,speaker.y,floor_t-e]) rotate(atan2(lug.y,lug.x))
        for(a=[16,196])rotate(a)rotate_extrude(angle=148)
            translate([speaker_d/2+gap,0])square([1.2,speaker_rise+1+e]);
    for(s=[-1,1])pin(speaker+s*lug,4.2,floor_t-e,speaker_rise+e);
}
// Envelope covers mounting on the PCB or on the floor.
module battery_space(extra=0){
    translate([battery.x,battery.y,floor_t+0.01])
        linear_extrude(pcb_z-floor_t+e)
            rr(battery[2]+2*extra,battery[3]+2*extra,1);
}
module guides(){
    // Leave corners open for wires.
    bx=battery[2]/2+battery_gap;
    by=battery[3]/2+battery_gap;
    translate([battery.x,battery.y,floor_t-e])linear_extrude(2.4+e)
        for(s=[-1,1]){
            translate([s*(bx+0.7),0])rr(1.4,by,0.65);
            for(t=[-1,1])translate([t*bx/2,s*(by+0.7)])rr(bx*0.57,1.4,0.65);
        }
}
// Blend the rim into the recessed center with a series of sections.
module bowl_section(t){
    inset=2.4+7*t;
    z=dish*(1-cos(180*t))/2;
    translate([0,depth/2,z-e])linear_extrude(e)
        rr(width-2*inset,depth-2*inset,corner-2.4-2.8*t);
}
module bowl(){
    for(i=[0:7])hull(){bowl_section(i/8);bowl_section((i+1)/8);}
}
module foot(){
    r=foot_d/2;
    rotate_extrude()polygon([[0,0],[r,0],[r,foot_print_h-foot_chamfer],
                            [r-foot_chamfer,foot_print_h],[0,foot_print_h]]);
}
module base(){
    difference(){
        union(){
            difference(){
                outer(0,seam,1,0.25);
                band(wall,floor_t,seam-floor_t+e);
                if(dish>0)bowl();
            }
            for(p=feet)pin(p,foot_d+2*gap+1.9,0,dish+e);
            if(battery_guides)guides();
            ring(wall+fit,lip,floor_t-e,seam-floor_t+lip_h+e);
            if(front_clips)catches(0);
            difference(){
                union()for(p=mounts)pin(p,base_post_d,floor_t-e,pcb_z-floor_t+e);
                if(speaker_mount)pin(speaker,speaker_d+2*gap,0,pcb_z+e);
                battery_space(battery_gap);
            }
            if(speaker_mount)holder();
        }
        for(p=mounts){
            pin(p,through,-e,pcb_z+2*e);
            pin(p,head,-e,head_depth+e);
        }
        if(foot_seat>0)for(p=feet)pin(p,foot_d+2*gap,-e,foot_seat+e);
        if(speaker_mount)for(s=[-1,1])pin(speaker+s*lug,lug_pilot,dish+0.65,floor_t+speaker_rise);
        translate([0,0,-e])linear_extrude(floor_t+2*e)grille();
    }
}
module printed_top(){translate([0,depth,height])rotate([180,0,0])top();}
if(part=="top")printed_top();
else if(part=="base")base();
else if(part=="foot")foot();
else if(part=="layout"){
    base();
    translate([0,depth+7,0])printed_top();
}
else if(part=="assembly" || part=="exploded"){
    dist=part=="exploded"?22:0;
    color("#485560")base();
    color("#e4e6df")translate([0,0,dist])top();
    if(dist>0) %translate([battery.x,battery.y,floor_t+tape])
        linear_extrude(battery[4])rr(battery[2],battery[3],1);
    if(dist>0) %translate([0,pcb_y,pcb_z+dist/2])linear_extrude(pcb_t)
        difference(){rr(pcb_w,pcb_d,6);for(p=mounts)translate([p.x,p.y-pcb_y])circle(d=3);}
} else if(part!="check") assert(false,str("part = ",part));
