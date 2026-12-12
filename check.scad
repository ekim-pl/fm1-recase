// The only expected solid is a 1 mm cube.
// A 0.01 mm Z offset excludes nominal mating faces.
include <fm1.scad>
part = "check";
module board(){
    translate([0,pcb_y,pcb_z+0.01])linear_extrude(pcb_t-0.02)rr(pcb_w,pcb_d,6);
}
translate([width,0,0])cube(1);
intersection(){top();translate([0,0,-0.01])base();}
intersection(){insert();top();}
intersection(){insert();translate([0,0,-0.01])base();}
intersection(){board();union(){base();top();insert();}}
intersection(){battery_space();base();}
if(speaker_mount)intersection(){
    pin(speaker,speaker_d,floor_t+speaker_rise+0.01,speaker_h-0.01);
    union(){base();battery_space();}
}
intersection(){
    base();
    union()for(p=feet)translate([p.x,p.y,foot_seat-foot_tape-0.01])rotate([180,0,0])foot();
}
