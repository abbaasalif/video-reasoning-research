import mujoco as m
model=m.MjModel.from_xml_string('<mujoco><worldbody><geom type="sphere" size="1"/></worldbody></mujoco>')
with m.Renderer(model,height=128,width=192) as r:
 d=m.MjData(model);m.mj_forward(model,d);r.update_scene(d);print(r.render().shape)
