"""Downloads the optional f-k migration module (mig_fk.py) next to the GPRPy files.
Run once:  python installMigration.py   (needs internet)"""
import urllib.request

print('!' * 76)
print('You are downloading an external software with a more restrictive license\n')
print('If you are a student or researcher using it for non-commercial purposes,\nthen you should be fine. Otherwise, please see the license here:\n')
print('https://www.crewes.org/ResearchLinks/FreeSoftware/\n')
print('and here:\n')
print('https://github.com/njwilson23/irlib\n')

urllib.request.urlretrieve("https://raw.githubusercontent.com/AlainPlattner/irlib/master/external/mig_fk.py", "mig_fk.py")
print('saved mig_fk.py')
