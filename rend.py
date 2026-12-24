import bpy,sys,numpy as np,math,subprocess
def setup(var,res,samples=48,bg=None,items=('jacket','trousers')):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    for k in items:
        d=np.load(k+'_uvw.npz');t=np.load(k+'_vt.npz'); me=bpy.data.meshes.new(k); me.from_pydata(d['V'].tolist(),[],d['F'].tolist()); u=me.uv_layers.new(name='UV0'); u.data.foreach_set('uv',d['uv'].astype(np.float32).ravel()); me.shade_smooth()
        me.normals_split_custom_set_from_vertices(t['N'].tolist())
        o=bpy.data.objects.new(k,me); bpy.context.collection.objects.link(o); m=bpy.data.materials.new(k); m.use_nodes=True; me.materials.append(m); n=m.node_tree.nodes;L=m.node_tree.links; b=n['Principled BSDF']
        def im(f,nc):
            i=n.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'/opt/pusula/{f}'); 
            if nc: i.image.colorspace_settings.name='Non-Color'
            return i
        L.new(im(f'{k}_{var}.png',0).outputs[0],b.inputs['Base Color']); nm=n.new('ShaderNodeNormalMap'); nm.uv_map='UV0'; L.new(im(f'{k}_n.png',1).outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.78; b.inputs['Sheen Weight'].default_value=.12
    r=s.render; r.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.max_bounces=3; r.resolution_x,r.resolution_y=res; r.film_transparent=bg is None; s.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.68,.78,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
    c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);s.camera=co
    rig=bpy.data.objects.new('rig',None);bpy.context.collection.objects.link(rig)
    for e,p,col in ((3.6,(52,0,-38),(1,.95,.88)),(1.3,(65,0,60),(.8,.9,1)),(2.2,(55,0,165),(1,1,1))):
        l=bpy.data.lights.new('l','SUN');l.energy=e;l.angle=.25;l.color=col;o=bpy.data.objects.new('l',l);o.rotation_euler=[math.radians(a) for a in p];o.parent=rig;bpy.context.collection.objects.link(o)
    return s,co,rig
def shot(S,out,az,el,center,scale):
    s,co,rig=S; a,e=math.radians(az),math.radians(el); D=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)])
    co.location=np.array(center)+D*4;co.rotation_euler=(math.pi/2-e,0,a);co.data.ortho_scale=scale;rig.rotation_euler=(0,0,a);s.render.filepath=out;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    S=setup('a',(760,1050)); f=[]
    for i,(az,el) in enumerate([(0,4),(28,10),(180,4)]): shot(S,f'/tmp/r{i}.png',az,el,(0,0,-.15),1.68); f.append(f'/tmp/r{i}.png')
    subprocess.run(['convert',*f,'-background','#8b9096','-alpha','remove','+append','look2.png'])
