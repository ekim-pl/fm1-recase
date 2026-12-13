"""One exterior UV layout for the STL preview, OBJ and FullSpectrum."""
from math import copysign, hypot


def layout(points, faces, profile, part, wrap):
    # The slicer translates STL vertices to local coordinates. Recover the center
    # and bed plane from the mesh, including the tall posts inside the base.
    xs, ys, zs = zip(*points)
    cx, cy, bed = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, min(zs)
    w, d, radius = profile["width"], profile["depth"], profile["corner"]
    top = part == "top"
    height = profile["height"]-profile["seam"] if top else profile["seam"]
    bevel = .85 if top else 1.
    margin = height+.25 if wrap else 0
    uv, edge, xyz = [], [], []
    for px, py, pz in points:
        x, y, z = px-cx, py-cy, pz-bed
        xyz.append((x,y,z))
        # Distance and normal from the nearest point of the rounded rectangle's
        # inner core. Only the outline defined by outer() in fm1.scad is a wall.
        dx = copysign(max(0,abs(x)-w/2+radius), x)
        dy = copysign(max(0,abs(y)-d/2+radius), y)
        length = hypot(dx,dy)
        inset = max(0,bevel-z,z-height+.25)
        wall = wrap and z <= height+.0001 and abs(length-radius+inset)<.001
        edge.append(wall)
        if wall:
            # Unfold around the perimeter, compensating for the inward seam bevel.
            offset = (z+2*max(0,z-height+.25))/length
            x, y = x+dx*offset, y+dy*offset
        # View both exteriors with the keyboard edge at the bottom of the image.
        direction = 1 if top else -1
        uv.append((.5+.9*direction*x/(w+2*margin), .5+.9*direction*y/(d+2*margin)))

    def exterior(face):
        a,b,c = (xyz[i] for i in face)
        z = max(a[2],b[2],c[2])
        if z < .0001:
            return True
        if all(edge[i] for i in face):
            return True
        # The underside includes a recessed floor and sloping transition. Ignore
        # vertical cutouts, posts, interior faces and the speaker grille walls.
        if top or z > profile["dish"]+.0001:
            return False
        # Slicer recentering can tilt a vertical triangle by a few microradians.
        ux,uy,uz = (b[i]-a[i] for i in range(3))
        vx,vy,vz = (c[i]-a[i] for i in range(3))
        return uy*vx-ux*vy > .01*hypot(uy*vz-uz*vy, uz*vx-ux*vz)

    return uv, [exterior(face) for face in faces]
