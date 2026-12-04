"""Author a compact, breed-specific armature and smooth weights for the welded body."""
from mathutils import Vector
import bpy
import numpy as np


def ramp(x, low, high):
    t = np.clip((x-low)/(high-low), 0, 1)
    return t*t*(3-2*t)


def geometry_weights(vertices, teddy):
    x, y, z = vertices.T
    head = ramp(z, 1.04, 1.36) * (1-ramp(y, .20, .68))
    if teddy:
        tail = ramp(y, .49, .65) * ramp(x, .25, .46) * (1-ramp(z, .60, .71))
    else:
        tail = ramp(y, .56, .79) * ramp(-x, .24, .47) * (1-ramp(z, .37, .46))
    front = ramp(-y, .02, .28) * (1-ramp(z, .25, .73))
    paw_l = front * ramp(-x, .065, .25)
    paw_r = front * ramp(x, .065, .25)
    chest = ramp(z, .27, .89) * (1-head) * (1-tail)
    # At any vertex, facial, limb and tail masks are spatially disjoint.
    vals = np.stack([np.maximum(0, 1-head-tail-paw_l-paw_r-chest), chest,
                     head, paw_l, paw_r, tail], axis=1)
    vals[vals < .015] = 0
    vals /= vals.sum(axis=1)[:,None]
    return vals


def build_rig(face, teddy):
    meshes = [ob for ob in bpy.context.scene.objects if ob.type == 'MESH']
    elbow_x = .312 if teddy else .237
    bones = [
        ('Body', (0, .23, .49), None, False),
        ('Chest', (0, -.02, .80), 'Body', False),
        ('Head', (0, -.07, 1.24 if teddy else 1.20), 'Chest', False),
        ('PawL', (-elbow_x, -.19, .54 if teddy else .53), 'Chest', False),
        ('PawR', (elbow_x, -.19, .54 if teddy else .53), 'Chest', False),
        ('Tail', (.30, .49, .40) if teddy else (-.29,.64,.26), 'Body', False),
        ('EyesL', tuple(face['eyes'][0,:3]), 'Head', False),
        ('EyesR', tuple(face['eyes'][1,:3]), 'Head', False),
    ]
    armature = bpy.data.armatures.new('KuroPetDeform')
    rig = bpy.data.objects.new('KuroPetRig', armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for name, at, parent, _ in bones:
        bone = armature.edit_bones.new(name)
        bone.head = at
        bone.tail = Vector(at) + Vector((0,0,.19))
        if parent:
            bone.parent = armature.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in meshes:
        if ob.name.startswith(('Coat.', 'Groom.')):
            array = np.empty(len(ob.data.vertices)*3,dtype=np.float32)
            ob.data.vertices.foreach_get('co',array)
            weights = geometry_weights(array.reshape(-1,3),teddy)
            if ob.name.startswith('Groom.'):
                # One constant transform per strand preserves the groom during bending.
                weights = weights[::5].repeat(5,axis=0)
            for col,(name,*_) in enumerate(bones[:6]):
                group = ob.vertex_groups.new(name=name)
                # Round influence levels to batch Blender API calls while retaining smooth falloffs.
                quant = np.maximum(0,np.rint(weights[:,col]*64).astype(int))
                for level in range(1,65):
                    indices = np.flatnonzero(quant == level).tolist()
                    if indices:
                        group.add(indices,level/64,'REPLACE')
        else:
            if ob.name == 'Eye.L':
                name = 'EyesL'
            elif ob.name == 'Eye.R':
                name = 'EyesR'
            elif ob.name.startswith('Bib.'):
                name = 'Chest'
            else:
                name = 'Head'
            ob.vertex_groups.new(name=name).add(list(range(len(ob.data.vertices))),1,'REPLACE')
        ob.parent = rig
        bind = ob.modifiers.new('Pose deformation','ARMATURE')
        bind.object = rig
    return rig
