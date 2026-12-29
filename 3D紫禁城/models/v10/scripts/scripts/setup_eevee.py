import bpy, math

bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/scene/taihedian_preview.blend")
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 4
scene.eevee.use_raytracing = False
scene.eevee.use_shadows = True
scene.eevee.shadow_resolution_scale = 1.0
scene.view_settings.exposure = -1.65

# Sun shining FROM South-East onto the South facade of Taihedian (raking golden morning sun)
sun_data = bpy.data.lights.new(name="MorningSun", type="SUN")
sun_data.energy = 11.5
sun_data.color = (1.0, 0.89, 0.73)
sun_data.angle = math.radians(1.0)
sun_obj = bpy.data.objects.new(name="MorningSun", object_data=sun_data)
sun_obj.rotation_euler = (math.radians(66.0), 0.0, math.radians(-38.0))
scene.collection.objects.link(sun_obj)

# Subtle warm sky/courtyard bounce fill so shadowed eaves & colonnade stay rich, not pitch black
bounce_data = bpy.data.lights.new(name="CourtyardBounce", type="SUN")
bounce_data.energy = 1.8
bounce_data.color = (1.0, 0.88, 0.74)
bounce_data.use_shadow = False
bounce_obj = bpy.data.objects.new(name="CourtyardBounce", object_data=bounce_data)
bounce_obj.rotation_euler = (math.radians(130.0), 0.0, math.radians(35.0))
scene.collection.objects.link(bounce_obj)

# Slightly cooler sky fill from North-West opposite the sun
skyfill_data = bpy.data.lights.new(name="SkyFill", type="SUN")
skyfill_data.energy = 1.1
skyfill_data.color = (0.76, 0.86, 1.0)
skyfill_data.use_shadow = False
skyfill_obj = bpy.data.objects.new(name="SkyFill", object_data=skyfill_data)
skyfill_obj.rotation_euler = (math.radians(55.0), 0.0, math.radians(140.0))
scene.collection.objects.link(skyfill_obj)

# Crisp readable "太和殿" gold text on plaque
if "TaihedianPlaqueText" in bpy.data.objects:
    bpy.data.objects["TaihedianPlaqueText"].data.size = 1.12

bpy.ops.wm.save_as_mainfile(filepath="/workspace/Qing_Imperial_Palace/scene/taihedian_eevee.blend")
