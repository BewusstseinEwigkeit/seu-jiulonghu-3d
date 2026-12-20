"""Blender-only packing of repeated trees and low planting. World transforms are retained."""
from collections import defaultdict

def make_group(b):
    tree=b.data.node_groups.new('共享植栽 · 逐点变换','GeometryNodeTree')
    tree.is_modifier=True
    tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    socket=tree.interface.new_socket(name='母版',in_out='INPUT',socket_type='NodeSocketObject')
    tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        n=tree.nodes.new(kind);n.location=(x,y)
        return n
    src=node('NodeGroupInput',-710,218)
    obj=node('GeometryNodeObjectInfo',-371,128)
    obj.inputs['As Instance'].default_value=True
    put=node('GeometryNodeInstanceOnPoints',85,248)
    value=node('FunctionNodeEulerToRotation',-205,-116)
    dest=node('NodeGroupOutput',372,248)
    for j,target in enumerate(['朝向','大小']):
        field=node('GeometryNodeInputNamedAttribute',-512,-124-j*179)
        field.data_type='FLOAT_VECTOR';field.inputs['Name'].default_value=target
        tree.links.new(field.outputs['Attribute'],value.inputs[0] if j==0 else put.inputs['Scale'])
    for a,c in [(src.outputs['Geometry'],put.inputs['Points']),(src.outputs['母版'],obj.inputs['Object']),
                (obj.outputs['Geometry'],put.inputs['Instance']),(value.outputs[0],put.inputs['Rotation']),
                (put.outputs['Instances'],dest.inputs['Geometry'])]:
        tree.links.new(a,c)
    return tree,socket.identifier

def distribute(b,kit,meshes):
    prototypes={};params=[]
    def plant(name,rows):
        if not params:params.extend(make_group(b))
        tree,identifier=params
        me=meshes[name]
        if me not in prototypes:
            # This unlinked source is referenced by the modifier and editable through the object socket.
            prototypes[me]=b.data.objects.new('母版 · '+name,me)
        points=b.data.meshes.new(name+' · 种植点')
        points.from_pydata([p[1:4] for p in rows],[],[])
        for attr,values in [('朝向',[e for p in rows for e in (0.,0.,p[4])]),
                            ('大小',[e for p in rows for e in p[5:8]])]:
            data=points.attributes.new(attr,'FLOAT_VECTOR','POINT')
            data.data.foreach_set('vector',values)
        points.update()
        batch=kit.instance(name+' · '+str(len(rows))+' 株',points)
        mod=batch.modifiers.new('按种植点复用','NODES')
        mod.node_group=tree
        if hasattr(mod,'properties') and hasattr(mod.properties,'inputs'):
            getattr(mod.properties.inputs,identifier).value=prototypes[me]
        else:mod[identifier]=prototypes[me]
        # The audit checks these against the evaluated graph, including after a cold reopen.
        batch['studio_instance_socket']=identifier
        batch['studio_instances']=len(rows)
        batch.update_tag()
    def layout(rows):
        groups=defaultdict(list)
        for row in rows:groups[row[0]].append(row)
        for name,part in groups.items():
            if len(part)>9 and name.startswith(('林带','乔木','园林木','远林','近郊林','庭灌','绿篱','枝条','叶丛','地被','灌木','花丛','芦苇','荷叶')):
                plant(name,part)
            else:yield from part
    return layout

