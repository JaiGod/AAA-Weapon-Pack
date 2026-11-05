@echo off
cd /d "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools"
del w_batch.done 2>nul
echo start> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\pistol.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- pistol 1 > w_anim_pistol.log 2>&1
echo pistol anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\pistol.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- pistol 1024 > w_export_pistol.log 2>&1
echo pistol export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\assault_rifle.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- assault_rifle 1 > w_anim_assault_rifle.log 2>&1
echo assault_rifle anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\assault_rifle.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- assault_rifle 1024 > w_export_assault_rifle.log 2>&1
echo assault_rifle export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\smg.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- smg 1 > w_anim_smg.log 2>&1
echo smg anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\smg.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- smg 1024 > w_export_smg.log 2>&1
echo smg export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\shotgun.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- shotgun 1 > w_anim_shotgun.log 2>&1
echo shotgun anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\shotgun.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- shotgun 1024 > w_export_shotgun.log 2>&1
echo shotgun export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\sniper_rifle.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- sniper_rifle 1 > w_anim_sniper_rifle.log 2>&1
echo sniper_rifle anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\sniper_rifle.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- sniper_rifle 1024 > w_export_sniper_rifle.log 2>&1
echo sniper_rifle export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\minigun.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- minigun 1 > w_anim_minigun.log 2>&1
echo minigun anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\minigun.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- minigun 1024 > w_export_minigun.log 2>&1
echo minigun export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\rocket_launcher.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- rocket_launcher 1 > w_anim_rocket_launcher.log 2>&1
echo rocket_launcher anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\rocket_launcher.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- rocket_launcher 1024 > w_export_rocket_launcher.log 2>&1
echo rocket_launcher export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\laser_rifle.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- laser_rifle 1 > w_anim_laser_rifle.log 2>&1
echo laser_rifle anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\laser_rifle.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- laser_rifle 1024 > w_export_laser_rifle.log 2>&1
echo laser_rifle export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\plasma_gun.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- plasma_gun 1 > w_anim_plasma_gun.log 2>&1
echo plasma_gun anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\plasma_gun.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- plasma_gun 1024 > w_export_plasma_gun.log 2>&1
echo plasma_gun export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\orbital_cannon.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- orbital_cannon 1 > w_anim_orbital_cannon.log 2>&1
echo orbital_cannon anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\orbital_cannon.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- orbital_cannon 1024 > w_export_orbital_cannon.log 2>&1
echo orbital_cannon export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\combat_knife.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- combat_knife 1 > w_anim_combat_knife.log 2>&1
echo combat_knife anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\combat_knife.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- combat_knife 1024 > w_export_combat_knife.log 2>&1
echo combat_knife export %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\katana.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_anim.py" -- katana 1 > w_anim_katana.log 2>&1
echo katana anim %errorlevel%>> w_batch.log
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\blender\katana.blend" -P "C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools\w_export_rbx.py" -- katana 1024 > w_export_katana.log 2>&1
echo katana export %errorlevel%>> w_batch.log
echo ok> w_batch.done