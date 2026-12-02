# ur5_vision_control

Projekt w ROS 2 do sterowania obrotem podstawy robota UR5 na podstawie kliknięć myszą w oknie kamery.

## Co trzeba pobrać

Potrzebne pakiety do zainstalowania na Ubuntu (przy założeniu, że jest już ROS 2 i Docker):

    sudo apt update
    sudo apt install -y ros-$ROS_DISTRO-ur-robot-driver
    sudo apt install -y ros-$ROS_DISTRO-ur-client-library
    sudo apt install -y python3-opencv
    sudo apt install -y python3-colcon-common-extensions
    sudo apt install -y git

## Instalacja projektu

1. Tworzymy folder roboczy i wchodzimy do src:

    mkdir -p ~/ros2_ws/src
    cd ~/ros2_ws/src

2. Klonujemy repozytorium:

    git clone <LINK_DO_REPOZYTORIUM>

3. Wracamy do głównego katalogu, budujemy paczkę i ładujemy środowisko:

    cd ~/ros2_ws
    colcon build --packages-select ur5_vision_control
    source ~/ros2_ws/install/setup.bash

## Konfiguracja URSim (jednorazowo)

1. Odpalamy symulator:

    ros2 run ur_client_library start_ursim.sh -m ur5

2. Wchodzimy w przeglądarce na [http://192.168.56.101:6080/vnc.html](http://192.168.56.101:6080/vnc.html).
3. W ustawieniach URCaps (Installation -> URCaps -> External Control) wpisujemy Host IP 192.168.56.1 oraz port 50002.
4. W zakładce Program dodajemy bloczek External Control i zapisujemy program.

## Uruchomienie

Najpierw w jednym terminalu włączamy symulator i klikamy w przeglądarce zasilanie robota (ON -> START) oraz Play przy programie z External Control:

    # ur5_vision_control

Projekt w ROS 2 do sterowania obrotem podstawy robota UR5 na podstawie kliknięć myszą w oknie kamery.

## Co trzeba pobrać

Potrzebne pakiety do zainstalowania na Ubuntu (przy założeniu, że jest już ROS 2 i Docker):

    sudo apt update
    sudo apt install -y ros-$ROS_DISTRO-ur-robot-driver
    sudo apt install -y ros-$ROS_DISTRO-ur-client-library
    sudo apt install -y python3-opencv
    sudo apt install -y python3-colcon-common-extensions
    sudo apt install -y git

## Instalacja projektu

1. Tworzymy folder roboczy i wchodzimy do src:

    mkdir -p ~/ros2_ws/src
    cd ~/ros2_ws/src

2. Klonujemy repozytorium:

    git clone <LINK_DO_REPOZYTORIUM>

3. Wracamy do głównego katalogu, budujemy paczkę i ładujemy środowisko:

    cd ~/ros2_ws
    colcon build --packages-select ur5_vision_control
    source ~/ros2_ws/install/setup.bash

## Konfiguracja URSim (jednorazowo)

1. Odpalamy symulator:

    ros2 run ur_client_library start_ursim.sh -m ur5

2. Wchodzimy w przeglądarce na [http://192.168.56.101:6080/vnc.html](http://192.168.56.101:6080/vnc.html).
3. W ustawieniach URCaps (Installation -> URCaps -> External Control) wpisujemy Host IP 192.168.56.1 oraz port 50002.
4. W zakładce Program dodajemy bloczek External Control i zapisujemy program.

## Uruchomienie

Najpierw w jednym terminalu włączamy symulator i klikamy w przeglądarce zasilanie robota (ON -> START) oraz Play przy programie z External Control:

    ros2 run ur_client_library start_ursim.sh -m ur5

W drugim terminalu odpalamy cały projekt (sterownik, RViz i nasze węzły):

    ros2 launch ur5_vision_control ur5_vision.launch.py

Na prawdziwym robocie w laboratorium podajemy jego IP:

    ros2 launch ur5_vision_control ur5_vision.launch.py robot_ip:=<IP_ROBOTA>

## Jak to działa

Program składa się z dwóch węzłów i pliku launch:
- camera_node pobiera obraz z kamery USB, pokazuje go w oknie i po kliknięciu myszką wysyła współrzędne (x, y) na temat /point.
- ur5_controller_node odbiera punkt z /point oraz aktualną pozycję przegubów z /joint_states. Jeśli kliknięcie było w górnej połowie okna, obraca podstawę robota (shoulder_pan_joint) w jedną stronę, a jeśli w dolnej, to w drugą. Gotową trajektorię wysyła na /joint_trajectory_controller/joint_trajectory.
- ur5_vision.launch.py uruchamia wszystko jedną komendą razem ze sterownikiem UR5 i RVizem.

W drugim terminalu odpalamy cały projekt (sterownik, RViz i nasze węzły):

    ros2 launch ur5_vision_control ur5_vision.launch.py

Na prawdziwym robocie w laboratorium podajemy jego IP:

    ros2 launch ur5_vision_control ur5_vision.launch.py robot_ip:=<IP_ROBOTA>

## Jak to działa

Program składa się z dwóch węzłów i pliku launch:
- camera_node pobiera obraz z kamery USB, pokazuje go w oknie i po kliknięciu myszką wysyła współrzędne (x, y) na temat /point.
- ur5_controller_node odbiera punkt z /point oraz aktualną pozycję przegubów z /joint_states. Jeśli kliknięcie było w górnej połowie okna, obraca podstawę robota (shoulder_pan_joint) w jedną stronę, a jeśli w dolnej, to w drugą. Gotową trajektorię wysyła na /joint_trajectory_controller/joint_trajectory.
- ur5_vision.launch.py uruchamia wszystko jedną komendą razem ze sterownikiem UR5 i RVizem.
