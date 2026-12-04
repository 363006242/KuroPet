"""Build editable Blender scenes, PBR GLBs and studio/atlas captures locally."""
import argparse
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import build_rig


def srgb(value):
    return value / 12.92 if value <= .04045 else ((value+.055)/1.055)**2.4


def pbr(name, rgb, roughness, *, coat=0, sheen=0, vertex=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    linear = tuple(srgb(v) for v in rgb)
    mat.diffuse_color = (*linear,1)
    shader.inputs['Base Color'].default_value = (*linear,1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Coat Weight'].default_value = coat
    shader.inputs['Coat Roughness'].default_value = .28
    shader.inputs['Sheen Weight'].default_value = sheen
    if vertex:
        colors = mat.node_tree.nodes.new('ShaderNodeVertexColor')
        colors.layer_name = 'ArtistTint'
        mat.node_tree.links.new(colors.outputs['Color'],shader.inputs['Base Color'])
    return mat


def geometry(name, vertices, faces, materials, colors=None, indices=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices.tolist() if isinstance(vertices,np.ndarray) else vertices, [], faces.tolist() if isinstance(faces,np.ndarray) else faces)
    mesh.update()
    ob = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(ob)
    for material in materials:
        mesh.materials.append(material)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=np.bool_))
    if indices is not None:
        mesh.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
    if colors is not None:
        attr = mesh.color_attributes.new(name='ArtistTint',type='BYTE_COLOR',domain='POINT')
        encoded = np.column_stack([colors,np.ones(len(colors))]).astype(np.float32)
        attr.data.foreach_set('color_srgb',encoded.ravel())
        mesh.color_attributes.render_color_index = 0
    return ob


def rounded_detail(name, center, radii, material, nose=False):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=center)
    ob = bpy.context.object
    ob.name = name
    for vert in ob.data.vertices:
        x,y,z = vert.co
        if nose:
            x *= .87+.24*z
            z += .075*(1-x*x)*max(-y,0)
        vert.co = (x*radii[0],y*radii[1],z*radii[2])
    ob.data.materials.append(material)
    for face in ob.data.polygons:
        face.use_smooth = True
    return ob


def thread(name, points, radius, material, taper=False, resolution=7):
    points = np.array(points,dtype=np.float64)
    verts, faces = [], []
    for j, point in enumerate(points):
        a = Vector(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized()
        b = a.cross(Vector((0,1,0))).normalized()
        if b.length < .1:
            b = a.cross(Vector((0,0,1))).normalized()
        c = a.cross(b)
        k = radius if not taper else radius*(.23+.77*math.sin(math.pi*j/(len(points)-1))**.55)
        for i in range(resolution):
            theta = math.tau*i/resolution
            verts.append(tuple(point + np.asarray(b*math.cos(theta)+c*math.sin(theta))*k))
            if j:
                u = j*resolution+i
                v = j*resolution+(i+1)%resolution
                faces.append((u,v,v-resolution,u-resolution))
    return geometry(name,verts,faces,[material])


def make_face(data, teddy):
    iris = pbr('Eye · smoky obsidian',(.080,.058,.046),.17,coat=.46)
    ink = pbr('Nose · satin obsidian',(.098,.073,.058),.247,coat=.27)
    stitched = pbr('Mouth · brown-black',(.151,.096,.067) if teddy else (.104,.080,.069),.74)
    for k,(x,y,z,r) in enumerate(data['eyes']):
        rounded_detail('Eye.L' if k==0 else 'Eye.R',(x,y,z),(r,r*.54,r*(.94 if teddy else 1.04)),iris)
    x,y,z,r = data['nose']
    rounded_detail('Muzzle.Nose',(x,y,z),(r,r*.63,r*(.64 if teddy else .83)),ink,True)
    thread('Muzzle.Smile',data['smile'],.0088 if teddy else .0065,stitched,True)
    if teddy:
        # Tiny horizontal stitching tight to the centre of the nose.
        endpoint = data['smile'][len(data['smile'])//2]
        points = np.linspace(np.array([x,y+.030,z-.057]),endpoint,12)
        thread('Muzzle.Philtrum',points,.004,stitched,True)


def make_bib(grid):
    linen = pbr('Bib · cream cotton',(.973,.944,.859),.91,sheen=.18)
    lace = pbr('Bib · white openwork',(.963,.959,.928),.93,sheen=.16)
    piping = pbr('Bib · custard satin piping',(.995,.821,.419),.58,sheen=.23)
    cotton_thread = pbr('Bib · raised embroidery',(.994,.971,.911),.84)
    rows,cols,_ = grid.shape
    faces, indices = [], []
    for j in range(rows-1):
        for k in range(cols-1):
            u,v = (j+.5)/(rows-1), (k+.5)/(cols-1)
            ulocal = (u*16) % 1
            ring = ((ulocal-.5)/.26)**2+((v-.853)/.058)**2
            tiny = ((ulocal-.13)/.13)**2+((v-.940)/.031)**2
            if v>.740 and .07<u<.93 and (ring<1 or tiny<1):
                continue
            i = j*cols+k
            faces.append((i,i+cols,i+cols+1,i+1))
            indices.append(int(v>.728))
    bib = geometry('Bib.Cutwork',grid.reshape(-1,3),faces,[linen,lace],indices=indices)
    solid = bib.modifiers.new('Cotton fabric thickness','SOLIDIFY')
    solid.thickness = .0033
    a = grid[:,33].copy()
    a[:,1] -= .007
    thread('Bib.YellowPiping',a,.010,piping)
    b = grid[:,-1].copy()
    b[:,1] -= .003
    thread('Bib.ScallopBinding',b,.0057,cotton_thread)
    # An original folded yellow bow sewn slightly off centre.
    index = rows//2 + 9
    bx,by,bz = grid[index,25] + (0,-.024,.016)
    for side in (-1,1):
        theta = np.linspace(0,math.tau,26)
        pts = [(bx+side*.045*(1-math.cos(t)),by-.012*math.sin(t),
                bz+.028*math.sin(t)+.013*(1-math.cos(t))) for t in theta]
        thread('Bib.BowLoop',pts,.010,piping)
    rounded_detail('Bib.BowKnot',(bx,by-.006,bz),(.020,.016,.018),piping)


def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def studio_light(label,loc,energy,size,rgb):
    ld = bpy.data.lights.new(label,'AREA')
    ld.energy,ld.shape,ld.size,ld.color = energy,'DISK',size,rgb
    ob = bpy.data.objects.new(label,ld)
    bpy.context.collection.objects.link(ob)
    ob.location=loc
    ob.rotation_euler=(Vector((0,0,1.11))-ob.location).to_track_quat('-Z','Y').to_euler()


def studio(scene):
    scene.render.engine='BLENDER_EEVEE_NEXT'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.31
    scene.world.color=(.25,.25,.25)
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.53,.61,.72,1)
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.4
    studio_light('Large warm softbox',(-3.7,-4.5,6.1),410,3.8,(1.0,.91,.79))
    studio_light('Front diffusion',(2.8,-4.1,3.0),225,4.1,(.84,.92,1))
    studio_light('Soft edge light',(1.8,3.4,5.3),490,3.5,(1,.94,.82))
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.014))
    floor=bpy.context.object
    floor.name='Studio floor'
    floor.data.materials.append(pbr('Studio · warm porcelain',(.778,.745,.701),.89))
    camera_data=bpy.data.cameras.new('Orthographic study')
    camera_data.type='ORTHO'
    camera=bpy.data.objects.new('Orthographic study',camera_data)
    bpy.context.collection.objects.link(camera)
    scene.camera=camera
    return camera,floor


def place_camera(camera,yaw,elevation,scale,target):
    yaw,elevation=math.radians(yaw),math.radians(elevation)
    direction=Vector((math.sin(yaw)*math.cos(elevation),-math.cos(yaw)*math.cos(elevation),math.sin(elevation)))
    camera.location=Vector(target)+direction*7
    camera.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=scale


def render(scene,camera,directory,label,yaw,elevation,scale,target,resolution,transparent=False):
    scene.render.film_transparent=transparent
    scene.render.resolution_x=scene.render.resolution_y=resolution
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
    scene.render.filepath=str(directory/(label+'.png'))
    place_camera(camera,yaw,elevation,scale,target)
    bpy.ops.render.render(write_still=True)


def build(args,name):
    reset()
    source=np.load(args.geometry/(name+'.npz'))
    teddy=name=='cream-teddy'
    coat=pbr('Short velvet undercoat' if teddy else 'Ivory directional undercoat',(.80,.75,.65),.92,sheen=.28,vertex=True)
    fur=pbr('Groom · soft plush' if teddy else 'Groom · swept terrier',(.83,.79,.73),.91,sheen=.31,vertex=True)
    geometry('Coat.Watertight',source['verts'],source['faces'],[coat],colors=source['colors'])
    count=len(source['fur'])//5
    standard=count*2//3
    for name_, first, end in [('Groom.Wisps', 0, standard), ('Groom.HighDetail', standard, count)]:
        vertices=slice(first*5,end*5)
        faces=source['strands'][first*3:end*3]-first*5
        wisps=geometry(name_,source['fur'][vertices],faces,[fur],colors=source['fur_colors'][vertices])
        wisps.data.normals_split_custom_set_from_vertices(source['strand_normals'][vertices].tolist())
    make_face(source,teddy)
    if teddy:
        make_bib(source['bib'])
    mouth = source['smile'][len(source['smile'])//2].copy()
    mouth[1] -= .017
    mouth[2] -= .027
    dark = pbr('Mouth interior',(.115,.055,.049),.79)
    pink = pbr('Tongue satin',(.925,.420,.443),.60)
    rounded_detail('Expression.Open',mouth,(.077,.030,.074),dark)
    rounded_detail('Expression.Tongue',mouth+(0,-.033,-.047),(.039,.034,.041),pink)
    rig=build_rig(source,teddy)
    if not args.no_export:
        path=args.assets/(name+'.glb')
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_yup=True,
                                  export_apply=True,export_materials='EXPORT',export_normals=True,
                                  export_texcoords=False,export_animations=False,export_vertex_color='ACTIVE',
                                  export_all_vertex_colors=False)
    for name_ in ('Expression.Open','Expression.Tongue'):
        bpy.data.objects[name_].hide_render=True
    if args.models_only:
        return
    scene=bpy.context.scene
    camera,floor=studio(scene)
    target=(0,.015,1.18)
    angles=[('front',0,7,2.83,target),('45',45,13,2.83,target),('side',90,6,2.83,target),
            ('back',180,6,2.83,target),('face',-7,8,1.83,(0,-.18,1.65))]
    if args.witness:
        angles=angles[:1]
    if args.atlas_only:
        angles=[]
    for label,yaw,elevation,scale,aim in angles:
        render(scene,camera,args.renders,name+'-'+label,yaw,elevation,scale,aim,args.resolution)
    if not args.witness:
        floor.hide_render=True
        for i,yaw in enumerate((-25,-13,0,13,25)):
            render(scene,camera,args.renders,name+'-atlas-'+str(i),yaw,7,2.70,(0,0,1.18),384,True)
        # Generate pose sprites using the same skinned mesh as the desktop GLB.
        for label,poses in [
            ('blink', {'EyesL':(0,0,0), 'EyesR':(0,0,0)}),
            ('tilt', {'Head':(0,.24,0)}),
            ('tap-l',{'PawL':(-.30,0,0)}),
            ('tap-r',{'PawR':(-.30,0,0)}),
            ('sleep',{'Chest':(.51,0,0),'Head':(-.26,0,0),'PawL':(-.37,0,0),'PawR':(-.37,0,0)}),
            ('pant', {'Head':(-.075,0,0)}),
            ('wag', {'Tail':(0,.43,0)}),
            ('yawn', {'Head':(-.15,0,0)}),
        ]:
            for bone in rig.pose.bones:
                bone.rotation_mode='XYZ'
                bone.rotation_euler=poses.get(bone.name,(0,0,0))
                bone.scale=(1,.08 if label in ('blink','sleep') and bone.name in ('EyesL','EyesR') else 1,1)
                bone.location=(0,-.18 if label=='sleep' and bone.name=='Chest' else 0,0)
            bpy.data.objects['Expression.Open'].hide_render=label not in ('yawn','pant')
            bpy.data.objects['Expression.Tongue'].hide_render=label!='pant'
            render(scene,camera,args.renders,name+'-atlas-'+label,0,7,2.70,(0,0,1.18),384,True)
        for bone in rig.pose.bones:
            bone.rotation_euler=(0,0,0)
            bone.scale=(1,1,1)
            bone.location=(0,0,0)
        bpy.data.objects['Expression.Open'].hide_render=True
        bpy.data.objects['Expression.Tongue'].hide_render=True
        floor.hide_render=False
        place_camera(camera,43,13,2.83,target)
        scene.render.filepath = '//renders/'
        for library in list(bpy.data.libraries):
            bpy.data.libraries.remove(library, do_unlink=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blends/(name+'.blend')),compress=True)


def main():
    p=argparse.ArgumentParser()
    for field in ['geometry','assets','renders','blends']:
        p.add_argument(field,type=lambda arg:Path(arg).resolve())
    p.add_argument('--models-only',action='store_true')
    p.add_argument('--witness',action='store_true')
    p.add_argument('--atlas-only',action='store_true')
    p.add_argument('--no-export',action='store_true')
    p.add_argument('--resolution',type=int,default=1024)
    p.add_argument('--pet',choices=['cream-teddy','white-westie'])
    params=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for dest in [params.assets,params.renders,params.blends]:
        dest.mkdir(parents=True,exist_ok=True)
    for name in ([params.pet] if params.pet else ['cream-teddy','white-westie']):
        build(params,name)


if __name__ == '__main__':
    main()
