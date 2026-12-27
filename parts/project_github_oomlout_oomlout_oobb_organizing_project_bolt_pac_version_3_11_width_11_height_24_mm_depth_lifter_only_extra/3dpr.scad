width = 11;
depth = 24;
part = "spacer";
positions = [[-75, -75], [-75, -30], [-75, 30], [-75, 75], [75, -75], [75, -30], [75, 30], [75, 75], [-45, -75], [0, -75], [45, -75]];

// Original 11 x 11 OOBB frame with three alternative outputs and one spare.
$fn = 50;
span = width*15-1;

module bar(w,h) {
    hull() for(i=[-1,1], j=[-1,1])
        translate([i*(w/2-5),j*(h/2-5),0]) cylinder(r=5,h=3);
}
module frame() {
    for(i=[-1,1]) {
        translate([0,i*75,0]) bar(span,14);
        translate([i*75,0,0]) bar(14,span);
    }
    for(angle=[45,135]) rotate([0,0,angle]) bar(14,span*sqrt(2)-10);
}
centres = part=="single" ? [[0,0]] : positions;
difference() {
    union() {
        if(part=="shelf" || part=="base") frame();
        if(part!="base") for(p=centres) translate(p) cylinder(h=depth,r=7);
    }
    for(p=centres) translate(p) cylinder(h=depth,r=3.25);
}
