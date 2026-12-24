# RMUL 哨兵新生练习工作区

先让一辆车在比赛开始后自己开到指定点，再试着改它的决策。第一次只需要看 [学生节点](src/sentry_control/student_controller.py) 和 [入口行为树](src/behavior/behavior_trees/competition_main.xml)。

这份仓库包含 ROS 2 Humble 工作区、行为树节点和一个导航例子。场地、车、传感器和模拟裁判由队内的 RMULSim 提供，需另行获取。仓库中不含 UE 工程或实车驱动。

## 1. 先拿到自己的副本

1. 登录 GitHub，打开 [模板](https://github.com/LingDuColchicine/RMUL-Sentry-Starter)。若提示 404，先让负责人确认你有读取权限。
2. 点 **Use this template → Create a new repository**。选自己的账号，仓库名可用 `my-sentry-ws`，建议选 Private。每个人向自己的仓库提交作业。
3. 在新仓库的 Code 菜单复制 SSH 地址。把下面的 YOUR_NAME 换成你的 GitHub 用户名。如果还没配置 SSH，可以用 Code 菜单里的 HTTPS 地址。

```bash
git clone git@github.com:YOUR_NAME/my-sentry-ws.git
cd my-sentry-ws
git remote -v
python -X utf8 check_workspace.py
```

macOS 用 `python3`。确认 origin 指向自己的仓库。依赖源码已经包含在 src 中，不需要额外下载子模块。自检只检查目录和示例入口，最终以实际编译、启动结果为准。

## 2. 第一次在模拟器里跑起来

准备好带 ROSBridge 的 RMULSim、Python 3.9 以上和 Docker Desktop。启动 Docker Desktop，等引擎可用。Windows 使用 Linux 容器。宿主机无需单独安装 ROS 2。请让 Docker 能读取你的项目目录。

打开 RMULSim 的 **资源管理与 ROS 2 配置**。先用一辆车练习。

1. 左边点「选择文件夹」，选刚才的 `my-sentry-ws`，也就是能看到 README 和 src 的那层。核对路径后点「确认登记」。这一步会同时登记工作区和里面的行为树包。
2. 右边选「红方配置」，按下表设置。也可以从左边选中一项再点「填入红方草稿」。先选工作区，然后选行为树包，最后核对入口。更换包会重新选择默认入口。
3. 点「检查」→「保存并编译」。首次编译会下载依赖，请等输出显示成功。再点「启动」，已经有旧容器时用「重启」。
4. 点「选用到红方」，确认**当前选用**显示自己的方案。左边选中、右侧编辑草稿或保存方案都不会自动切换车辆。
5. 返回开局页选择「自动操控」。可以按界面提示长按跳阶段键，直到进入比赛。准备、自检和倒计时期间示例会等待。
6. 比赛开始后观察小地图。车辆应驶向中央附近，停在目标容差内。第一轮测试让另一辆车避开这个目标。再次测试前重启对应侧容器，示例客户节点只提交一次树。

| 右侧项目 | 第一次选什么 |
| --- | --- |
| 方案名称 | 姓名-导航练习-01 |
| 运行后端 | ROS 2 |
| 导航坐标 | **场地 map · 双方共用** |
| ROS 工作区 | my-sentry-ws |
| 行为树包 | my-sentry-ws · 内置，对应 src/behavior |
| 入口 XML | competition_main.xml |

蓝方操作相同。两车可选不同仓库，也可共用代码、选择不同入口。两个容器使用不同 ROS Domain，话题名可以相同。两边若共用同一份 XML，修改文件会影响下次加载它的双方。

## 3. 车为什么会动

```text
模拟裁判 ── /referee/common/game_status ─┐
模拟定位 ── /robot_pose ─────────────────┴→ student_controller
                                               ↓ /manual_start
行为树服务器把话题值写入黑板 → XML 检查启动信号和比赛阶段
                                               ↓ SendNav2Goal
                           /navigate_to_pose → 模拟导航 → 车辆移动
                                               ↓
                                    反馈剩余距离和结果
```

- **话题**适合持续传递数据。学生节点订阅比赛状态和位置，收到过定位、比赛阶段为 4、启动话题已有订阅者时，发布一次 Int32 的 1。
- **黑板**是树中各节点共享数据的地方。[服务器](src/behavior/src/behavior_server.cpp) 把启动消息保存为 `manual_start`。XML 通过 `{@manual_start}` 读取它。
- **条件节点**回答“现在可以开始吗”。`IsManualStart` 和 `IsGameStatus` 都成功后，树才开始导航。条件未满足时，下面的等待分支保持 RUNNING。示例仅做开局检查，途中需要打断导航时应另写持续检查逻辑。
- **Action** 适合需要时间的任务。树通过 `SendNav2Goal` 发目标，导航过程中返回 RUNNING，完成后返回 SUCCESS，失败则返回 FAILURE。可以在「日志」找 `onGoalReceived`、`Student ready` 和 `Navigation succeeded!`。

## 4. 第一次改代码

**练习 A，换一个目的地。** 打开 [competition_main.xml](src/behavior/behavior_trees/competition_main.xml)，把目标改为下方示例。保存后重启红方容器，重新开局。

```xml
<SendNav2Goal goal="1.27;5.12;0.65" action_name="navigate_to_pose"/>
```

三个数依次为 x、y、朝向。单位是米、米、弧度。正 X 为 0，逆时针为正。场地范围是 0 ≤ x < 12、0 ≤ y < 8。墙内或无法通行的位置也会失败。蓝方可试 `10.73;2.88;0.65`，双方坐标都按同一张地图填写。

**练习 B，经过两个点。** 用下方节点替换单点导航节点。竖线分隔目标，最终点检查朝向。比较日志和实际路径。

```xml
<SendNav2ThroughPoses goals="1.27;5.12;0.65|6.12;4.08;0.65"
                      action_name="navigate_through_poses"/>
```

**练习 C，自己写判断。** 在学生节点订阅 `/referee/common/robot_performance`，读取 `current_hp`。先打印血量，再试着根据血量改变启动条件。解释为什么只在出发前判断一次，不能实现途中撤退。用控制台调整血量并记录实际现象。

| 想看什么 | 接口 | 类型 |
| --- | --- | --- |
| 比赛阶段 | /referee/common/game_status | dji_referee_protocol/msg/GameStatus |
| 自身位置和驾驶朝向 | /robot_pose | geometry_msgs/msg/PoseStamped |
| 血量与供电 | /referee/common/robot_performance | dji_referee_protocol/msg/RobotPerformance |
| 场地卡与控制区 | /referee/common/rfid_status、/referee/common/field_event | RFIDStatus、FieldEvent |
| 启动信号 | /manual_start | std_msgs/msg/Int32 |
| 导航目标 | /navigate_to_pose、/navigate_through_poses | nav2_msgs/action/NavigateToPose、NavigateThroughPoses |
| 路径和受阻原因 | /navigation/path、/navigation/status | nav_msgs/msg/Path、std_msgs/msg/String |

## 5. 调试与提交

| 现象或改动 | 怎么处理 |
| --- | --- |
| 找不到自己的工作区 | 检查 src/BehaviorTree.ROS2 是否存在，重新登记仓库根目录 |
| 航点未标定 | 检查是否选了场地 map 模式。实车航点模式只接受已有标定表 |
| 容器运行但车辆不动 | 看「当前选用」、自动操控、阶段 4、定位和日志。点「诊断」查看最后一次快照。比赛中点「手动信号」可单独检查树能否收到 1 |
| 改了已有 XML | 保存后重启对应容器。新 XML 还要用唯一的树 ID，重新扫描、选择、选用 |
| 改了 Python、C++、消息或 YAML | 重新编译再重启。新增 C++ 插件需在 [CMakeLists.txt](src/behavior/CMakeLists.txt) 添加库并加入 plugin_libs |
| 想恢复之前的策略 | 用 Git 查看改动或切换到自己的历史分支，再按改动类型重启或编译 |
| 想给负责人复现问题 | 记录提交号、阵营、目标、阶段、日志和预期行为。不要提交密钥、build、install 或 log 目录 |

```bash
git status
git diff
git add src/behavior/behavior_trees/competition_main.xml src/sentry_control/student_controller.py
git commit -m "调整导航目标和开局条件"
git push
```

## 6. 与实车的关系

本模板采用队内独立 main 的 `behavior` 包名和启动入口。仿真通过 `use_sim_time=true` 获取时钟。模板保留消息、行为树插件和 Nav2 Action 接口，裁判包只生成消息，未携带串口驱动。学生节点由 RMULSim 容器额外启动。

实车 BT_Nav 快照内有名为 `pb2025_sentry_behavior` 的旧包，启动文件、参数和资源路径也不同。移植时先让队员核对实车实际加载的包和树 ID。优先迁移自己改过的节点和 XML，保留车端驱动和消息包，不要把本仓库整体塞进现有 src 造成同名包冲突。核对 /robot_pose 来源、TF、话题类型、导航坐标和 use_sim_time。示例目标仅用于模拟场地。

在配置好 Humble 和队内依赖的 Linux 环境中，可以在独立目录做编译检查。以下命令不会启动实车。

```bash
source /opt/ros/humble/setup.bash
colcon build --executor sequential --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
ros2 pkg prefix behavior
ros2 interface show dji_referee_protocol/msg/GameStatus
ros2 launch behavior pb2025_sentry_behavior_launch_new.py --show-args
```

## 7. 基础代码来源

保留上游文件的版权和许可信息。依赖与教学代码一起保存，方便没有上游私有仓库权限的队员使用。更新时请按版本核对接口。

| 目录 | 上游仓库及提交 | 取用范围 |
| --- | --- | --- |
| behavior | unnc-aim/27UL_Sentry_behavior · 12dd3c9c | 服务端、客户端、启动参数和 8 个基础插件，精简编译清单，替换教学入口 |
| BehaviorTree.ROS2 | unnc-aim/BehaviorTree.ROS2 · 62d124d5 | 运行库和接口包 |
| dji_referee_protocol | unnc-aim/dji_referee_protocol · cf28347b | 消息定义，精简构建 |
| auto_aim_interfaces | SMBU-PolarBear-Robotics-Team/auto_aim_interfaces · 5eab0e04 | 消息接口 |
| pb_rm_interfaces | SMBU-PolarBear-Robotics-Team/pb_rm_interfaces · 66c8bee0 | 消息接口 |

