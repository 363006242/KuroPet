"""Build the watertight, art-directed coat meshes for the two KuroPet models.

Coordinates are X across, -Y towards the viewer and Z up. Construction fields
are sampled and blended before meshing. The exported coat has no primitive seams.
"""
from pathlib import Path
import argparse
import math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes


def soft_union(a, b, blend):
    w = np.clip(.5 + .5 * (b - a) / blend, 0, 1)
    return (1 - w) * b + w * a - blend * w * (1 - w)


def volume(x, y, z, center, radius, power=2, twist=0):
    x, y, z = x - center[0], y - center[1], z - center[2]
    if twist:
        cos, sin = math.cos(twist), math.sin(twist)
        x, z = cos * x - sin * z, sin * x + cos * z
    return ((abs(x / radius[0]) ** power + abs(y / radius[1]) ** power +
             abs(z / radius[2]) ** power) ** (1 / power) - 1) * min(radius)


def coat_noise(x, y, z):
    return (np.sin(x * 59 + np.sin(z * 32)) * np.cos(y * 77 - z * 13) +
            .35 * np.cos(x * 129 + y * 103 - z * 113))


class Sculpt:
    def __init__(self, teddy):
        self.teddy = teddy
        self.name = 'cream-teddy' if teddy else 'white-westie'
        self.tilt = -.018 if teddy else -.086
        self.pivot = 1.63
        self.eyes = ((-.244, 1.652), (.244, 1.652)) if teddy else ((-.223, 1.595), (.223, 1.595))
        self.nose = (.0, 1.461) if teddy else (.0, 1.411)
        self.eye_radius = .052 if teddy else .055

    def to_head(self, x, z):
        c, s = math.cos(self.tilt), math.sin(self.tilt)
        return c*x - s*(z-self.pivot), s*x + c*(z-self.pivot) + self.pivot

    def from_head(self, x, z):
        c, s = math.cos(self.tilt), math.sin(self.tilt)
        return c*x + s*(z-self.pivot), -s*x + c*(z-self.pivot) + self.pivot

    def ear_coordinates(self, x, z, side):
        x, z = self.to_head(x, z)
        h = (z - 1.823) / .355
        center = side * (.359 + .120 * np.clip(h, 0, 1)) + .004 * side
        return x - center, h

    def velvety_head(self, x, y, z):
        skull = volume(x, y, z, (0, .033, 1.717), (.621, .519, .536), 2.22)
        chin = volume(x, y, z, (0, -.205, 1.392), (.552, .462, .311), 2.19)
        snout = volume(x, y, z, (0, -.416, 1.421), (.475, .316, .237), 2.23)
        head = soft_union(soft_union(skull, chin, .138), snout, .116)
        for side in (-1, 1):
            lobe = volume(x, y, z, (side * .643, .013, 1.615),
                          (.231, .257, .313), 2.42, side * .84)
            tip = volume(x, y, z, (side * .776, -.026, 1.509),
                         (.183, .224, .226), 2.14, side * .31)
            head = soft_union(head, soft_union(lobe, tip, .154), .073)
        return head

    def terrier_head(self, x, y, z):
        temples = volume(x, y, z, (0, .009, 1.637), (.533, .448, .419), 1.98)
        jaw = volume(x, y, z, (0, -.196, 1.364), (.355, .323, .235), 2.23)
        bridge = volume(x, y, z, (0, -.404, 1.451), (.265, .292, .175), 2.28)
        head = soft_union(soft_union(temples, jaw, .125), bridge, .12)
        for side in (-1, 1):
            cheek = volume(x, y, z, (side * .268, -.281, 1.386),
                           (.233, .262, .225), 2.29)
            brow = volume(x, y, z, (side * .205, -.304, 1.690),
                          (.221, .141, .137), 2.05, side * -.23)
            head = soft_union(soft_union(head, cheek, .111), brow, .092)
            height = (z - 1.823) / .355
            fraction = np.clip(height, 0, 1)
            center = side * (.359 + .120 * fraction) + .004 * side
            width = .196 * (1 - fraction) ** .82 + .035
            raw_ear = ((abs(x - center) / width)**2.36 +
                       (abs(y - (.003 + .077 * fraction)) / (.145 - .050 * fraction))**2.2) ** (1 / 2.29)
            ear = (raw_ear - 1) * .102
            top = (height - .997) * .355
            bottom = (0 - height) * .355
            ear = -soft_union(-ear, -top, .084)
            ear = -soft_union(-ear, -bottom, .069)
            head = soft_union(head, ear, .13)
        return head

    def field(self, x, y, z):
        hx, hz = self.to_head(x, z)
        if self.teddy:
            head = self.velvety_head(hx, y, hz)
            seat = volume(x, y, z, (0, .160, .554), (.535, .487, .553), 2.17)
            chest = volume(x, y, z, (0, -.077, .823), (.412, .381, .438), 2.13)
            blend = .105
        else:
            head = self.terrier_head(hx, y, hz)
            seat = volume(x, y, z, (0, .345, .510), (.401, .562, .463), 2.16)
            chest = volume(x, y, z, (-.018, -.048, .864), (.385, .375, .505), 2.18)
            blend = .137
        result = soft_union(seat, chest, .174)
        for side in (-1, 1):
            if self.teddy:
                foreleg = volume(x, y, z, (side*.320, -.234, .451), (.187, .241, .396), 2.32, side*.12)
                footprint = volume(x, y, z, (side*.327, -.330, .164), (.227, .274, .184), 2.55)
                haunch = volume(x, y, z, (side*.339, .192, .294), (.220, .327, .272), 2.26)
            else:
                foreleg = volume(x, y, z, (side*.207, -.163, .467), (.151, .207, .381), 2.11, side*.11)
                footprint = volume(x, y, z, (side*.249, -.305, .147), (.187, .280, .160), 2.53)
                haunch = volume(x, y, z, (side*.294, .335, .280), (.191, .359, .256), 2.33, side*.1)
            result = soft_union(result, haunch, .127)
            result = soft_union(result, soft_union(foreleg, footprint, .115), .105)
        if self.teddy:
            tail = volume(x, y, z, (.354, .522, .413), (.162, .247, .206), 2.29, .48)
        else:
            tail = volume(x, y, z, (-.278, .701, .265), (.150, .278, .151), 2.19, -.29)
            tail = soft_union(tail, volume(x, y, z, (-.456, .762, .248), (.217, .124, .104), 2.06, -.23), .093)
        result = soft_union(result, tail, .082)
        result = soft_union(result, head, blend)
        # Make shallow socket recesses and a mouth crease in the coat itself.
        for eye_x, eye_z in self.eyes:
            d = volume(hx, y, hz, (eye_x, -.458 if self.teddy else -.422, eye_z),
                       (.082, .108 if self.teddy else .119, .078), 2.1)
            result = -soft_union(-result, d, .024)
        variation = coat_noise(x, y, z)
        if not self.teddy:
            variation += .68 * np.sin(x*28+y*11+z*19) * np.cos(z*25-y*8)
        result += variation * (.0044 if self.teddy else .0050)
        return -soft_union(-result, z, .012)

    def front(self, x, z):
        """Locate the outermost coat intersection along the muzzle/chest ray."""
        x, z = np.broadcast_arrays(x, z)
        y = np.linspace(-1.10, -.05, 96)
        d = self.field(x[...,None], y, z[...,None])
        i = np.argmax(d < 0, axis=-1)
        next_d = np.take_along_axis(d, i[...,None], axis=-1)[...,0]
        prev_i = np.maximum(i-1, 0)
        prev_d = np.take_along_axis(d, prev_i[...,None], axis=-1)[...,0]
        t = np.clip(prev_d / np.maximum(1e-6, prev_d - next_d), 0, 1)
        return np.where(np.any(d < 0, axis=-1), y[prev_i]+(y[i]-y[prev_i])*t, -.19)

    def coat_color(self, positions, normals):
        x,y,z = positions.T
        hx,hz = self.to_head(x,z)
        jitter = np.clip(coat_noise(x,y,z) * .012, -.028, .028)
        ny = np.maximum(0, -normals[:,1])
        front = np.clip((-y-.13)*3,0,1)
        socket = np.zeros(len(positions))
        for ex,ez in self.eyes:
            socket = np.maximum(socket, np.exp(-((hx-ex)/.112)**2 - ((hz-ez)/.099)**2) * front)
        nx,nz = self.nose
        muzzle = np.exp(-((hx-nx)/.42)**2 - ((hz-nz+.037)/.21)**2)*front
        if self.teddy:
            upper = np.clip((hz-1.65)*1.6,0,1)
            ear = np.clip((np.abs(hx)-.51)*3,0,1)*np.exp(-((hz-1.64)/.49)**2)
            base = np.array([.887,.696,.406])
            color = (base + upper[:,None]*[.057,.101,.148] + muzzle[:,None]*[.065,.101,.137]
                     - ear[:,None]*[.062,.093,.125] - socket[:,None]*[.103,.092,.069])
            rosy = np.exp(-((np.abs(hx)-.285)/.12)**2-((hz-1.39)/.11)**2)*front
            color += rosy[:,None]*[.023,-.032,-.039]
        else:
            base = np.array([.866,.832,.756])
            color = (base + np.clip((z-.35)/2,0,1)[:,None]*[.097,.097,.098]
                     + muzzle[:,None]*[.023,.022,.020] - socket[:,None]*[.15,.13,.108])
            for side in (-1,1):
                u,h = self.ear_coordinates(x,z,side)
                widen = .123*(1-np.clip(h,0,1))+.019
                inner = np.clip((1-abs(u/widen))*5,0,1)*np.clip((h-.19)*9,0,1)*np.clip((.86-h)*12,0,1)
                inner *= np.clip((ny-.31)*2.2,0,1)*np.clip((-y+.108)*12,0,1)
                color = color*(1-inner[:,None]*.88) + inner[:,None]*.88*np.array([.784,.486,.464])
        return np.clip(color+jitter[:,None], .03, 1.0)

    def facial_geometry(self, out):
        eyes = []
        for x,z in self.eyes:
            wx,wz = self.from_head(x,z)
            y = float(self.front(wx,wz))
            # The inner lip of the eye socket remains behind the exposed iris.
            y = min(y-.020, -.428 if self.teddy else -.430)
            eyes.append([wx, y, wz, self.eye_radius])
        x,z = self.from_head(*self.nose)
        nose = np.array([x, float(self.front(x,z))-.032, z, .092 if self.teddy else .080])
        t = np.linspace(-1,1,35)
        if self.teddy:
            x,z = self.from_head(t * .104, 1.343 + .027*t**2 + .008*t**4)
        else:
            x,z = self.from_head(t * .097, 1.302 + .029*t**2)
        smile = np.column_stack([x,self.front(x,z)-.004,z])
        out.update(eyes=np.array(eyes), nose=nose, smile=smile)


def normalize(values):
    return values / np.maximum(np.linalg.norm(values, axis=-1, keepdims=True), 1e-8)


def coat_mesh(sculpt, step):
    start = np.array([-1.05,-.99,-.07])
    end = [1.07,1.06,2.48]
    axes = [np.arange(a,b,step,dtype=np.float32) for a,b in zip(start,end)]
    x,y,z = np.meshgrid(*axes, indexing='ij', sparse=True)
    scalar_field = sculpt.field(x,y,z)
    verts, faces, _, _ = marching_cubes(scalar_field.astype(np.float32), 0, spacing=(step,)*3,
                                       gradient_direction='descent', allow_degenerate=False)
    # Surface noise can create isolated sub-voxel pockets. Keep the one exterior
    # component before computing normals, colors and groom roots.
    edges = faces[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    graph = coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])),
                       shape=(len(verts), len(verts))).tocsr()
    components, labels = connected_components(graph, directed=False)
    if components > 1:
        shell = labels == np.bincount(labels).argmax()
        indices = np.cumsum(shell) - 1
        faces = indices[faces[shell[faces].all(axis=1)]]
        verts = verts[shell]
    verts += start
    eps = .004
    x,y,z = verts.T
    delta = np.column_stack([
        sculpt.field(x+eps,y,z)-sculpt.field(x-eps,y,z),
        sculpt.field(x,y+eps,z)-sculpt.field(x,y-eps,z),
        sculpt.field(x,y,z+eps)-sculpt.field(x,y,z-eps)])
    norms = normalize(delta)
    tris = verts[faces]
    surface_normal = np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    if np.mean(np.sum(surface_normal*norms[faces].mean(1),axis=1)) < 0:
        faces = faces[:,[0,2,1]]
    return verts, faces, norms


def groom(sculpt, verts, faces, normals, count, rand):
    triangles = verts[faces]
    edges = triangles[:,1:] - triangles[:,0,None]
    area = np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    ids = rand.choice(len(faces),count,p=area/area.sum())
    a = rand.uniform(0,1,count)
    b = rand.uniform(0,1,count)
    a,b = np.where(a+b>1,1-a,a),np.where(a+b>1,1-b,b)
    weights = np.column_stack([1-a-b,a,b])[:,:,None]
    starts = (triangles[ids]*weights).sum(1)
    orient = normalize((normals[faces[ids]]*weights).sum(1))
    x,y,z = starts.T
    hx,hz = sculpt.to_head(x,z)
    front = np.clip((-y-.19)*4,0,1)*np.clip(-orient[:,1]*2,0,1)
    exclusion = np.ones(count)
    for eye_x,eye_z in sculpt.eyes:
        dist = np.sqrt(((hx-eye_x)/.081)**2 + ((hz-eye_z)/.079)**2)
        exclusion *= 1-np.clip((1.28-dist)*2.2,0,1)*front
    nose_x,nose_z = sculpt.nose
    nose_dist = np.sqrt(((hx-nose_x)/.127)**2 + ((hz-nose_z)/.075)**2)
    exclusion *= 1-np.clip((1.1-nose_dist)*3,0,1)*front
    exclusion *= np.clip(z*16,0,1)
    if sculpt.teddy:
        bib_z = .592 + .403 * np.minimum(abs(x)/.452,1)**1.8
        bib_top = 1.005 + .101*np.minimum(abs(x)/.452,1)**1.52
        cover = (np.abs(x)<.454) & (z>bib_z) & (z<bib_top) & (y<-.21)
        exclusion[cover] = 0
    chosen = rand.uniform(0,1,count) < exclusion
    starts,orient,hx,hz,front = starts[chosen],orient[chosen],hx[chosen],hz[chosen],front[chosen]
    x,y,z = starts.T
    n = len(starts)
    if sculpt.teddy:
        length = rand.uniform(.011,.041,n) * (1+.25*np.exp(-((hz-1.77)/.7)**2))
        flow = np.column_stack([hx*.18, np.full(n,-.12), np.full(n,-.73)])
        tangential = .66
        width = rand.uniform(.00065,.00185,n)
    else:
        length = rand.uniform(.016,.049,n)
        lower_face = np.clip((1.66-hz)*4,0,1)*np.exp(-((hz-1.4)/.31)**2)*front
        tuft = np.exp(-(hx/.31)**2 - ((hz-1.94)/.18)**2)
        length *= 1+lower_face*.42+tuft*.44
        flow = np.column_stack([hx*(.56+2.3*lower_face), np.full(n,-.15), -.92+tuft*2.6])
        tangential = 1.20
        width = rand.uniform(.00075,.00205,n)
    flow += rand.normal(0,.17,(n,3))
    flow -= orient * np.sum(flow*orient,axis=1,keepdims=True)
    flow = normalize(flow)
    side = normalize(np.cross(orient,flow))*width[:,None]
    length = length[:,None]
    mid = starts + length*(orient*.54+flow*.29*tangential)
    tip = starts + length*(orient*.42+flow*tangential)
    thread_points = np.stack([starts-side,starts+side,mid-side*.52,mid+side*.52,tip],1).reshape((-1,3))
    f = np.arange(n)*5
    thread_faces = np.stack([np.column_stack([f,f+1,f+2]),np.column_stack([f+1,f+3,f+2]),
                             np.column_stack([f+2,f+3,f+4])],1).reshape((-1,3))
    color = sculpt.coat_color(starts,orient)
    mottled = rand.uniform(-.055,.050,(n,1))
    color = np.clip(color+mottled,.02,1)
    tint = (np.array([.989,.863,.628]) if sculpt.teddy else np.array([.997,.979,.936]))
    root = np.clip(color*.95,0,1)
    middle = color*.83+tint*.17
    light = color*.71+tint*.29
    colors = np.stack([root,root,middle,middle,light],1).reshape((-1,3))
    strand_normals = normalize(orient + flow * .25).repeat(5,axis=0)
    return thread_points, thread_faces, colors, strand_normals


def generate(directory, step, hair_count, pet=None):
    directory.mkdir(parents=True,exist_ok=True)
    for teddy in (True,False):
        sculpt = Sculpt(teddy)
        if pet and sculpt.name != pet:
            continue
        verts, faces, normals = coat_mesh(sculpt, step)
        fur, strands, fur_colors, strand_normals = groom(sculpt,verts,faces,normals,hair_count,np.random.default_rng(471 if teddy else 931))
        out = dict(verts=verts, faces=faces, colors=sculpt.coat_color(verts,normals),
                   fur=fur, strands=strands, fur_colors=fur_colors, strand_normals=strand_normals)
        sculpt.facial_geometry(out)
        if teddy:
            t,v = np.meshgrid(np.linspace(-1,1,129),np.linspace(0,1,45),indexing='ij')
            x = t*(.427+.023*v)
            top = .995 + .122*abs(t)**1.52
            frill = .015*np.cos((t+1)*np.pi*12.5)
            bottom = .585 + .416*abs(t)**1.8 + frill
            z = top - (top-bottom)*v
            y = sculpt.front(x,z) - .016 - .012*v
            out['bib'] = np.stack([x,y,z],axis=-1)
        np.savez_compressed(directory/(sculpt.name+'.npz'),**out)
        print(sculpt.name, len(faces), 'coat triangles,', len(strands)//3, 'groomed ribbons')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--step',type=float,default=.023)
    parser.add_argument('--hair',type=int,default=30000)
    parser.add_argument('--pet', choices=['cream-teddy', 'white-westie'])
    args = parser.parse_args()
    generate(args.directory,args.step,args.hair,args.pet)
