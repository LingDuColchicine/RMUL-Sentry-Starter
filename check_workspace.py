"""Offline starter sanity check. No ROS or simulator required."""
import ast
from pathlib import Path
import xml.etree.ElementTree as ET

src = Path(__file__).resolve().parent / 'src'
for path in ('behavior', 'sentry_control', 'auto_aim_interfaces', 'pb_rm_interfaces',
             'dji_referee_protocol', 'BehaviorTree.ROS2/behaviortree_ros2',
             'BehaviorTree.ROS2/btcpp_ros2_interfaces'):
    pkg = src / path
    if ET.parse(pkg/'package.xml').findtext('name') != pkg.name or not (pkg/'CMakeLists.txt').is_file():
        raise SystemExit(f'请检查包名和 CMakeLists.txt：{pkg}')
ast.parse((src/'sentry_control/student_controller.py').read_text(encoding='utf8'))
bt = src/'behavior'
for name in ('launch/pb2025_sentry_behavior_launch_new.py', 'params/sentry_behavior_main.yaml'):
    if not (bt/name).is_file():
        raise SystemExit(f'缺少 {name}')
ids = set()
for path in (bt/'behavior_trees').glob('*.xml'):
    for tree in ET.parse(path).getroot().findall('BehaviorTree'):
        name = tree.get('ID')
        if not name or name in ids:
            raise SystemExit(f'{path} 的树 ID 缺失或重复：{name}')
        ids.add(name)
entry = ET.parse(bt/'behavior_trees/competition_main.xml').getroot()
if entry.get('main_tree_to_execute') != 'competition_main' or entry.find("./BehaviorTree[@ID='competition_main']") is None:
    raise SystemExit('请检查 competition_main 入口 ID')
print('PASS · 7 个 ROS 包、学生 Python 语法和默认入口。下一步在 RMULSim 选择场地 map 并编译。')

