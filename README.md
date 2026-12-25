# RMUL 哨兵新生开发与测评工作区

本仓库为 RMUL 导航组新生开发、调试与考核的基础 ROS 2 Humble 工作区，配合队内 **RMULSim** 模拟器运行（支持 **Windows x64** 与 **macOS Apple Silicon**，不含 UE 工程与实车驱动）。

根目录自带 `check_workspace.py`，改动后可执行快速静态自检（Windows 用 `python -X utf8 check_workspace.py`，macOS 用 `python3 -X utf8 check_workspace.py`）。

---

## 1. `src/` 目录结构说明

`src/` 下包含 **6 个顶层目录（共 7 个 ROS 2 包）**，分为**基础依赖（请勿修改）与开发区域（考核作答区）**：

| 目录 | 定位 | 用途与存放内容 |
| --- | --- | --- |
| `src/auto_aim_interfaces/` | 不可修改（参考库） | 视觉感知消息接口定义（`Target.msg`、`Armor.msg`、`Armors.msg` 等），供行为树与控制节点订阅模拟视觉结果。 |
| `src/dji_referee_protocol/` | 不可修改（参考库） | DJI 裁判系统 ROS 2 消息定义（比赛状态、血量、热量、RFID、增益、场地事件、伤害、约束等 33 个 `.msg`，仅含消息定义，不含实车串口驱动）。 |
| `src/pb_rm_interfaces/` | 不可修改（参考库） | 云台控制与状态消息定义（`Gimbal.msg`、`GimbalCmd.msg` 等）。 |
| `src/BehaviorTree.ROS2/` | 不可修改（基础依赖） | BehaviorTree.CPP v4 的 ROS 2 运行框架，内含 `behaviortree_ros2` 与 `btcpp_ros2_interfaces` 两个包，提供 `TreeExecutionServer`、`RosActionNode` 等基类。 |
| `src/behavior/` | **新生开发区**（保留框架） | 行为树核心包（**包名 `behavior` 及默认启动入口不可改名**），负责加载并按 20 Hz 执行行为树。内部结构见下方说明。 |
| `src/sentry_control/` | **新生开发区** | 学生 Python ROS 2 控制节点包，默认入口为 `student_controller.py`（容器启动时自动执行 `ros2 run sentry_control student_controller`）。示例已订阅定位与比赛状态并在开赛后发布 `/manual_start`。 |

### `src/behavior/` 内部说明

- `behavior_trees/`：**主要编写区**，存放行为树 XML（默认入口为 `competition_main.xml`）。
- `plugins/` 与 `include/behavior/plugins/`：**可扩展插件区**，当前内置 8 个基础插件：
  - 条件节点：`IsGameStatus`、`IsManualStart`、`IsRfidDetected`、`IsMapReady`、`IsTfReady`、`IsNav2Ready`
  - 动作节点：`SendNav2Goal`、`SendNav2ThroughPoses`
  - 新增自定义 C++ 插件时，需在 `src/behavior/CMakeLists.txt` 中编译为共享库并加入 `plugin_libs`。
- `src/`（`behavior_server.cpp`、`behavior_client.cpp`）：行为树服务端（将裁判、视觉、代价地图和 `/manual_start` 写入全局黑板）与客户端（向服务端提交入口树）。无特殊需要无需改动。
- `launch/pb2025_sentry_behavior_launch_new.py` 与 `params/sentry_behavior_main.yaml`：模拟器固定加载的启动文件与参数文件（**不可改名**；launch 内将 `behavior` 发布的 `cmd_vel` 重映射到 `cmd_vel_nav2_result`）。

---

## 2. 在 UE5 模拟器 RMULSim 中运行自己的行为树

> **本次考核统一使用「ROS 2 容器」，暂不使用「本地 XML」后端。** 开局页的本地 XML 快捷入口（含独立版自带的内置竞赛行为树）仅用于无 Docker 时快速体验模拟器界面；本地模式使用模拟器已有的节点实现，无法验证你在这个仓库里修改的 Python 控制节点和 C++ 插件。选 ROS 2 容器后，XML 仍然可以直接在电脑上编辑。

第一次建议先用原版 Starter 跑通红蓝双方，再尝试换树。已经跑通过的同学可以直接看 [2.6 更换行为树](#26-更换行为树) 和 [2.7 修改后怎样生效](#27-修改后怎样生效)。

### 2.1 准备环境（Windows / macOS 对照）

| 项目 | Windows (x64) | macOS (Apple Silicon / M 系列) |
| --- | --- | --- |
| 仓库路径示例 | `E:\RMUL_Sim\RMUL-Sentry-Starter` | `~/RMUL-Sentry-Starter`（建议路径不含空格） |
| Python 3.9+ | `python`（建议从官网安装并勾选 PATH） | `python3`（Apple Silicon 原生版，如 Homebrew 或 python.org） |
| Docker 容器引擎 | **Docker Desktop**（切换为 Linux 容器，`linux/amd64`） | **Docker Desktop for Mac**（推荐，自动运行 `linux/arm64`）或 **Colima**（须开启 UDP 转发，见下方说明） |
| 模拟器启动入口 | 双击 `启动仿真.bat` 或运行 `Windows/RMULSim.exe` | 双击 `启动仿真.command`（推荐）或打开 `Mac/RMULSim.app` |
| 首次下载解压处理 | 直接解压后运行 | 首次从网盘下载若被系统拦截，需在独立版目录执行一次 `xattr` 解除隔离（见下方） |

详细步骤：

1. 把仓库克隆或解压到本机。选目录时认准和本 README 同级的 `src`，避免选到解压后多出来的外层文件夹。
2. 安装 Python 3.9+ 与 Docker 引擎，宿主机无需单独安装 ROS 2，使用独立版也无需安装或打开 UE 编辑器。
   - **Windows**：启动 Docker Desktop 并确认处于 **Linux 容器**模式，等引擎就绪。
   - **macOS（Docker Desktop，推荐）**：安装 Apple Silicon 版 Docker Desktop 并启动，默认已共享 `/Users` 目录且支持 UDP 转发。
   - **macOS（Colima 轻量替代）**：启动时**必须**指定 `--port-forwarder grpc`（默认 `ssh` 仅转发 TCP，会丢弃模拟器所需的 UDP 27101/27102），并确保工作区位于挂载目录内（Colima 默认挂载 `$HOME`）：
     ```bash
     colima start --arch aarch64 --vm-type vz --mount-type virtiofs --port-forwarder grpc --cpu 4 --memory 6
     ```
3. 在仓库根目录打开终端，运行下面两条命令。第一条应显示 `PASS`，第二条应能看到 Server 信息（Windows 显示 `linux/amd64`，Apple Silicon 显示 `linux/arm64`）。静态自检通过只说明基础结构正常，容器能否编译还要看第 2.4 节。

   **Windows (PowerShell)：**
   ```powershell
   python -X utf8 check_workspace.py
   docker info
   ```

   **macOS (zsh)：**
   ```bash
   python3 -X utf8 check_workspace.py
   docker info
   ```

4. 启动 RMULSim 独立版：
   - **Windows**：双击独立版目录中的 `启动仿真.bat` 或 `Windows/RMULSim.exe`。
   - **macOS**：首次从 Google Drive / 浏览器下载解压后，先在终端进入独立版根目录解除 macOS 门禁并赋予执行权限，再双击 `启动仿真.command`（脚本会自动配置 `RMUL_ROOT`、`RMUL_PYTHON` 与 Docker 路径；分辨率可在开局页右上角或按 `Esc` 控制台随时调整）：
     ```bash
     xattr -dr com.apple.quarantine .
     chmod +x 启动仿真.command
     ```
5. 在开局界面进入「资源管理与 ROS 2 配置」。已经进入比赛时，按 `Esc` 打开比赛控制台，切换到「资源管理」。

### 2.2 登记工作区和行为树

**左侧登记电脑上有哪些文件，右侧决定哪辆车用哪些文件。** 登记只记录路径，不会复制仓库、编译代码或切换车辆。后续请在登记的那份仓库里修改文件。

1. 在左侧点「选择文件夹」，选中仓库根目录（如 Windows 的 `E:\RMUL_Sim\RMUL-Sentry-Starter` 或 macOS 的 `~/RMUL-Sentry-Starter`）。直接选择其下的 `src` 也能识别。
   - **macOS 提示**：首次点击「选择文件夹」或「选择 XML」时，系统可能弹出访达（Finder）或文件夹访问权限请求，请点击「允许」；如未弹出，也可在终端用 `pwd` 复制绝对路径，直接粘贴到输入框中再点「确认登记」。
2. 回到模拟器核对显示的路径。路径错了就取消并重选，正确才点「确认登记」。仅关闭文件选择窗口还没有完成登记。
3. 分别查看左侧的工作区和行为树包列表。应能找到以下两项，只需要登记一次。

| 资源 | 应选的目录（相对仓库根目录） | 它决定什么 |
| --- | --- | --- |
| ROS 工作区 | 仓库根目录 | 消息接口、BehaviorTree.ROS2 框架，以及本仓库的 `sentry_control` 控制节点 |
| 行为树包 | `src/behavior` | 可用的 C++ 节点、启动文件、参数和 XML 树 |

只在左侧点中一行会高亮该资源。要用它，可以点「填入红方草稿」或「填入蓝方草稿」，也可以直接按下一节在右侧下拉框选择。**草稿是还没应用的配置。**「重新扫描」只复查已登记的路径和工作区内的行为树包，不会搜索整个电脑，也不会重启程序。

### 2.3 先配置红方

切换到「红方配置」，按下表从上往下填。先选行为树包，最后选入口，因为切换包时程序会重新查找默认 XML。

| 界面字段 | 第一次照这样选 |
| --- | --- |
| 方案名称 | 你的名字-红方-入门 |
| 运行后端 | ROS 2 容器 |
| 导航坐标 | 场地 map · 双方共用（如果显示「自动匹配实车航点表」，点一下切换） |
| ROS 工作区 | `RMUL-Sentry-Starter` |
| 行为树包 | `RMUL-Sentry-Starter · src/behavior` |
| 入口 XML | 在「当前行为树包内 XML」中选择 `competition_main.xml` |

Starter 示例直接使用模拟场地坐标，单位为米。双方共用同一张地图，给两车填写相同的目标坐标，它们就会驶向同一个地方。换用其他队内项目时，按那棵树实际采用的坐标约定选择。

### 2.4 编译、启动并选用到车辆

在红方页面依次执行，每一步结束后再点下一步。

1. **检查**。看到「静态检查通过」后继续。这一步检查所选文件和组合，不会启动 ROS 2。
2. **保存并编译**。保存当前方案并构建 Docker 镜像。首次构建可能需要联网下载依赖（Apple Silicon 会原生构建 arm64 镜像）。等待日志显示成功，出现失败时先看第 2.8 节。
3. **启动**。在「ROS 2 容器控制」中点击「启动」。如果该侧已有旧容器，点「重启」。查看「日志」，确认行为树服务端接收了选定的树（`behavior_server received competition_main`）。编译成功只说明镜像已准备好。
4. **选用到红方**。核对「当前选用」里的方案名称和入口。只保存方案或只启动容器都不能代替这一步。
5. 切到「蓝方配置」，方案名改成「你的名字-蓝方-入门」，其余字段可先照抄红方。重复检查、保存并编译、启动和「选用到蓝方」。两车可以共用同一份源文件，容器需要分别启动。

**当前双车自动操控要求双方都已选用。** 如果只想测试红方，可让蓝方用一份未改动的 Starter 副本作对照。共用同一目录时，修改文件后两边下次加载都会读到改动。

### 2.5 开局后怎样判断跑通了

返回开局页，确认两侧都显示预期方案，选择「自动操控」。等待进入比赛阶段，或在允许跳过的阶段长按默认键 `G` 约一秒，逐阶段前进。默认示例只演示一次导航，按以下顺序工作。

1. 模拟器经桥接发布自身位置 `/robot_pose` 和比赛状态 `/referee/common/game_status`。
2. [学生控制节点](src/sentry_control/student_controller.py) 收到过定位，比赛阶段为 4 且已有订阅者时，发布一次 `/manual_start = 1`。在对应侧日志里可以找 `Student ready x=`。默认示例无需手动发信号。
3. [入口树](src/behavior/behavior_trees/competition_main.xml) 检查启动信号和比赛阶段，随后调用 `SendNav2Goal`，目标为 `6.12;4.08;0.65`，依次为 x、y 和朝向（米、米、弧度）。
4. 看小地图和车辆运动。准备阶段不动是正常现象。两车使用默认树时都会去同一个目标，可能相互挡路。示例没有写循环巡逻，到点后停下也正常。

### 2.6 更换行为树

**情况 A，改现有策略。** 用编辑器打开上面的入口树，保留原文件名和树 ID，修改目标或节点顺序，保存后重启对应侧容器。无需再登记文件夹。

**情况 B，在同一个包中新建一棵树。**

1. 复制 `src/behavior/behavior_trees/competition_main.xml` 到同目录，命名为 `practice_01.xml`。
2. 将新文件开头改成下面两行，保留原来的主体和结束标签。两处名字要一致，且不能与同一包里的其他树 ID 重复。只改文件名会留下重复 ID。

```xml
<root BTCPP_format="4" main_tree_to_execute="practice_01">
  <BehaviorTree ID="practice_01">
```

3. 修改新树的导航目标，保存。回到右侧重新展开「入口 XML」，选择 `practice_01.xml`。如果使用子树，确保引用的子树 ID 有对应定义，且所需节点已在选定包中注册。
4. 改一个新方案名，点击「检查」和「保存方案」，重启该侧容器，再点「选用到红方」或「选用到蓝方」。如果该组合尚未编译，先用「保存并编译」。

**情况 C，用另一个 Git 仓库里的行为树包。** 左侧点「选择文件夹」，选择同时含有 `package.xml` 和 `behavior_trees/` 的行为树包根目录，再「确认登记」。右侧保留原 ROS 工作区，只换行为树包和入口 XML，核对导航坐标，另起方案名，按第 2.4 节重新编译、启动和选用。这样控制节点和接口来自原工作区，行为树节点和策略来自另一个包。两边的消息和框架版本必须兼容，不能保证任意仓库都能混用。

**如果只收到一个 XML 文件**，左侧点「选择 XML」并「确认登记」，右侧保留 ROS 2 容器、工作区和行为树包，在「入口 XML」的「资源库独立 XML」中选它。容器只额外挂载这个独立文件，旁边的子树不会一起带进去。多文件作业建议放进所选包的 `behavior_trees/`，不要只交主树。导入 XML 也不会自动增加新的 C++ 节点。

### 2.7 修改后怎样生效

| 改了什么 | 接下来做什么 |
| --- | --- |
| 只改包内 XML，入口文件和主树 ID 不变 | 保存文件，重启对应侧容器，无需编译 |
| 新增或改选入口 XML、修改主树 ID | 重新选择入口，检查、保存方案、重启、重新选用。已有相同代码的镜像时无需重新编译 |
| 修改 Python 控制节点、C++ 源码或头文件、消息定义、CMake、launch 或 YAML 参数 | 保存并编译，成功后重启对应侧容器 |
| 换工作区或行为树包 | 重新核对包、入口和坐标，保存并编译，启动或重启，再选用 |
| 再跑一次已经执行完的默认示例 | 建议在新一局开始前重启对应侧容器。示例客户端启动时只提交一次树 |

这里的「重启」指模拟器中该侧的 ROS 2 容器，无需关闭 UE5 或重启 Docker。正在执行的树不会因为你在编辑器里按下保存就自动换成新逻辑。

### 2.8 常见问题

| 现象 | 优先检查 |
| --- | --- |
| 编译报 `failed to connect to the docker API` 或 `dockerDesktopLinuxEngine` | 启动 Docker Desktop（Windows 确认 Linux 容器）或 `colima start`（macOS），等终端 `docker info` 能显示 Server 后再点「保存并编译」。无需重新登记 |
| **[macOS]** 双击 `启动仿真.command` 提示“无法验证开发者”或无执行权限 | 在终端进入模拟器独立版根目录，执行 `xattr -dr com.apple.quarantine .` 与 `chmod +x 启动仿真.command` 后重新双击启动 |
| **[macOS / Colima]** 容器运行正常，但模拟器一直显示「等待连接」 | Colima 默认 `ssh` 转发不支持 UDP。请在 `~/.colima/<profile>/colima.yaml` 中确认 `portForwarder: grpc`（或使用 `--port-forwarder grpc` 启动），并核对 `docker context show` 指向该 Colima 实例 |
| **[macOS / Colima]** 编译通过，但启动容器时日志报错找不到 `competition_main.xml` | 确认工作区路径位于 Colima 已挂载目录内（默认 `$HOME`；若自定义了 `mounts`，请将工作区所在上级目录加入挂载并 `colima restart`） |
| **[macOS]** 点「选择文件夹 / 选择 XML」无弹窗或报错 | 在「系统设置 → 隐私与安全性」允许访问访达与文件，或直接在输入框粘贴绝对路径后点「确认登记」 |
| 选择文件夹后列表没变化 | 核对待登记路径，点「确认登记」。工作区应能找到 `src/BehaviorTree.ROS2`，行为树包应含 `package.xml` 和 `behavior_trees` |
| 左侧已选中，右侧还是旧内容 | 点「填入红方草稿」或「填入蓝方草稿」或使用右侧下拉框。选用前核对当前编辑的队伍 |
| 提示方案名重复 | 新方案换名保存。更新旧方案时先从方案列表加载原方案再改 |
| 提示 `Image missing or source changed` | 确认选对仓库和分支，为当前侧重新编译后再启动 |
| 容器启动失败或未确认收到入口树 | 点该侧「日志」，先看第一条具体错误。检查入口 ID、子树、插件和消息依赖 |
| 自动操控无法开始或开赛后不动 | 核对双方「当前选用」和容器状态。确认已经进入阶段 4，再找 `Student ready` 日志，依次排查定位、启动信号和导航目标 |

---

### 2.9 时间安排

你有一个寒假的时间来完成这个作业。作业完成的截止日期为 2027/2/14 (周日) 23:59:59。我们将会在开学之后找一个合适的时间来看看大家的作业。本次作业允许大家使用 AI 进行辅助开发，但是要求大家能够理解ROS2，行为树等相关的内容。

## 3. 模拟器预留 ROS 2 接口一览

模拟器与 ROS 2 容器通过独立桥接节点通信，红、蓝方容器各自隔离在不同的 `ROS_DOMAIN_ID`（红 `21` / 蓝 `22`）与根命名空间下，话题名完全一致，且默认启用 `use_sim_time:=true`。

### 3.1 控制输入与导航 Action（发往模拟器）

| 接口名 | 类型 | 作用与数据说明 |
| --- | --- | --- |
| `/navigate_to_pose` | `nav2_msgs/action/NavigateToPose` | 单点导航 Action。`header.frame_id` 为 `map` 或空；`场地 map` 模式下要求 `0 ≤ x < 12`、`0 ≤ y < 8` 且四元数有效；反馈 `current_pose`、`distance_remaining`。 |
| `/navigate_through_poses` | `nav2_msgs/action/NavigateThroughPoses` | 多点导航 Action，支持 `1~32` 个位姿点，校验同上；反馈另含 `number_of_poses_remaining`。 |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 直接底盘速度控制：`linear.x`（前向，m/s）、`linear.y`（左向，m/s）、`angular.z`（转向，rad/s），各分量须满足 `|v| ≤ 50`。**0.2 s 超时自动归零**，优先级高于 `/cmd_vel_nav2_result`；导航执行中会被导航速度覆盖。 |
| `/cmd_vel_nav2_result` | `geometry_msgs/msg/Twist` | 低优先级底盘速度话题（`behavior` 节点的 `cmd_vel` 默认重映射至此；`/cmd_vel` 有效期间忽略本话题）。 |
| `/cmd_spin` | `example_interfaces/msg/Float32` | 小陀螺自转角速度（rad/s，`|data| ≤ 50`，持续保持直至新指令）。 |
| `/gimbal_cmd`、`/gimbal_scan_cmd` | `pb_rm_interfaces/msg/GimbalCmd` | 云台控制（两话题等价，`yaw_type` 与 `pitch_type` 须一致，数值 `|v| ≤ 50`）：<br>• `ABSOLUTE_ANGLE (1)`：按 `position.yaw`、`position.pitch`（弧度）绝对角伺服，**保持 0.5 s**；<br>• `VELOCITY (2)`：按 `velocity.yaw`、`velocity.pitch`（rad/s）在 `yaw/pitch_min_range..max_range`（弧度）内往复扫描，**保持 0.2 s**。 |
| `/auto_aim_switch` | `std_msgs/msg/Int32` | 模拟器内置视觉自瞄开关（`0` 关闭，非 `0` 开启，持续保持）。 |
| `/shooter/cmd` | `std_msgs/msg/Bool` | 直接开火控制（`true` 开火 / `false` 停火，仅在比赛阶段 4 且允许发弹时生效，**保持 0.2 s**）。 |
| `/manual_start` | `std_msgs/msg/Int32` | 工作区内部启动信号（由 `student_controller` 或界面“手动信号”发布，`behavior_server` 写入黑板 `{@manual_start}`）。 |

### 3.2 位姿、运动、地图与状态反馈（模拟器发布）

| 话题名 | 类型 | 有效数据与说明 |
| --- | --- | --- |
| `/clock` | `rosgraph_msgs/msg/Clock` | 仿真时钟。 |
| `/tf` | `tf2_msgs/msg/TFMessage` | 坐标树：`map → odom → base_footprint → gimbal_yaw → gimbal_pitch`。 |
| `/robot_pose` | `geometry_msgs/msg/PoseStamped` | `map` 坐标系下车辆实时位置 `(x, y)` 与云台驾驶朝向（`x ∈ [0, 12)`、`y ∈ [0, 8)`，+X 为 0 rad，逆时针为正）。 |
| `/odom` | `nav_msgs/msg/Odometry` | `odom → base_footprint` 里程计位姿及底盘系线速度 `linear.x/y`、角速度 `angular.z`。 |
| `/imu/data` | `sensor_msgs/msg/Imu` | `base_footprint` 系三轴角速度 `angular_velocity` 与比力加速度 `linear_acceleration`（不提供姿态四元数，`orientation_covariance[0] = -1`）。 |
| `/gimbal` | `pb_rm_interfaces/msg/Gimbal` | 当前云台 `yaw`、`pitch`（弧度）。 |
| `/chassis/state` | `std_msgs/msg/Bool` | 底盘供电/使能状态。 |
| `/shooter/state` | `std_msgs/msg/Bool` | 发射机构当前是否允许且处于开火状态。 |
| `/map`、`/global_costmap/costmap` | `nav_msgs/msg/OccupancyGrid` | 静态场地栅格地图（`120×80`，分辨率 `0.1 m`，`TRANSIENT_LOCAL` QoS，`0` 通行 / `100` 障碍）；后者同时写入黑板 `{@nav_globalCostmap}`。 |
| `/navigation/path` | `nav_msgs/msg/Path` | 当前规划路径（`map` 系，约 10 Hz）。 |
| `/navigation/status` | `std_msgs/msg/String` | 导航状态：`idle` / `running` / `aligning` / `blocked` / `recovering` / `pose unavailable` / `success` / `failure`（异常时附 ` / no path`、` / blocked` 或 ` / stalled`）。 |

### 3.3 视觉感知与模拟裁判系统（模拟器发布）

`behavior_server` 会将下表带黑板键的话题自动写入行为树全局黑板（XML 中以 `{@键名}` 引用）；`.msg` 中未列出的实车扩展字段在模拟器中保持默认值 `0`。

| 话题名 | 类型 | 黑板键 | 模拟器实际填充字段 |
| --- | --- | --- | --- |
| `/tracker/target` | `auto_aim_interfaces/msg/Target` | `tracker_target` | `header`（`frame_id='gimbal_yaw'`）、`tracking`、`id='7'`、`armors_num=4`、`position.{x,y,z}`（m） |
| `/detector/armors` | `auto_aim_interfaces/msg/Armors` | `detector_armors` | `header`（`frame_id='gimbal_yaw'`）、`armors[]`（含 `number='7'`、`type='small'`、`pose.position`） |
| `/referee/common/game_status` | `dji_referee_protocol/msg/GameStatus` | `referee_gameStatus` | `game_progress`（1 准备 / 2 自检 / 3 倒计时 / 4 比赛中 / 5 结算）、`stage_remain_time`（s） |
| `/referee/common/robot_performance` | `dji_referee_protocol/msg/RobotPerformance` | `referee_robotPerformance` | `robot_id`（红 7 / 蓝 107）、`current_hp`、`maximum_hp`、`chassis_power_limit`（100）、`shooter_barrel_heat_limit`、`shooter_barrel_cooling_value`、`power_management_{gimbal,chassis,shooter}_output` |
| `/referee/common/robot_heat` | `dji_referee_protocol/msg/RobotHeat` | `referee_robotHeat` | `shooter_17mm_barrel_heat`（当前枪口热量） |
| `/referee/common/allowed_shoot` | `dji_referee_protocol/msg/AllowedShoot` | `referee_allowedShoot` | `projectile_allowance_17mm`（允许发弹量） |
| `/referee/common/rfid_status` | `dji_referee_protocol/msg/RFIDStatus` | `referee_rfidStatus` | `detected_rfid_bits_low`（RMUL 实际置位：`bit 19` 己方补给区、`bit 23` 中心增益点）、`detected_rfid_bits_high` |
| `/referee/common/robot_hp` | `dji_referee_protocol/msg/RobotHP` | `referee_robotHP` | `red_7_robot_hp`、`blue_7_robot_hp` |
| `/referee/common/robot_position` | `dji_referee_protocol/msg/RobotPosition` | `referee_robotPosition` | `x`、`y`（m）、`angle`（度，`0~360`） |
| `/referee/common/robot_buff` | `dji_referee_protocol/msg/RobotBuff` | `referee_robotBuff` | `recovery_buff`（0/25/33/50）、`cooling_buff`（100/150）、`defence_buff`（0/25/100） |
| `/referee/common/field_event` | `dji_referee_protocol/msg/FieldEvent` | `referee_fieldEvent` | `rmul_supply_area`（bool）、`central_highland` 与 `center_buff_point`（0 未占 / 1 己方 / 2 敌方） |
| `/referee/common/damage_state` | `dji_referee_protocol/msg/DamageState` | `referee_damageState` | 受击事件触发：`armor_id`、`damage_type`（0 弹丸 / 1 离线 / 5 撞击）；黑板内单 tick 后自动清空 |
| `/referee/common/game_result` | `dji_referee_protocol/msg/GameResult` | — | 仅结算阶段（阶段 5）发布：`winner`（0 平局 / 1 红胜 / 2 蓝胜） |
| `/referee/parsed/common/self_color` | `dji_referee_protocol/msg/SelfColor` | `referee_selfColor` | `color`（1 红方 / 2 蓝方） |
| `/referee/parsed/common/constraints` | `dji_referee_protocol/msg/Constraints` | `referee_constraints` | `shooter_heat`、`heat_limit`、`chassis_power_limit`（100）、`fire_allowed`、`speed_scale`（0 或 1） |

> 注：`/referee/common/ground_robot_position`（`GroundRobotPosition`）目前仅定期发送空占位消息，无有效坐标数据。
