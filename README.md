# ur5_vision_control

Paczka ROS 2 (Lyrical) umożliwiająca sterowanie obrotem podstawy robota Universal Robots UR5 na podstawie kliknięć myszą w oknie obrazu kamery.

---

## 1. Wymagane pakiety do pobrania

Przed uruchomieniem projektu na czystym systemie Ubuntu z zainstalowanym **ROS 2** oraz **Dockerem** należy pobrać wymagane pakiety (pojedyncze komendy):

1. Odświeżenie listy pakietów systemowych:

    sudo apt update

2. Pobranie sterownika robotów Universal Robots dla ROS 2 (`ur_robot_driver`):

    sudo apt install -y ros-$ROS_DISTRO-ur-robot-driver

3. Pobranie biblioteki klienckiej ze skryptem uruchamiającym symulator URSim:

    sudo apt install -y ros-$ROS_DISTRO-ur-client-library

4. Pobranie pakietu OpenCV dla Pythona do obsługi okna kamery:

    sudo apt install -y python3-opencv

5. Pobranie narzędzia `colcon` do budowania paczek ROS 2:

    sudo apt install -y python3-colcon-common-extensions

6. Pobranie narzędzia `git` do klonowania repozytorium:

    sudo apt install -y git

---

## 2. Struktura katalogów i instalacja projektu

W ROS 2 paczki umieszcza się wewnątrz katalogu `src` w przestrzeni roboczej (`~/ros2_ws/src`):

1. Utworzenie katalogu workspace i folderu źródłowego `src`:

    mkdir -p ~/ros2_ws/src

2. Wejście do folderu `src`:

    cd ~/ros2_ws/src

3. Pobranie (sklonowanie) repozytorium z GitHuba:

    git clone <LINK_DO_REPOZYTORIUM_NA_GITHUBIE>

4. Powrót do głównego katalogu workspace:

    cd ~/ros2_ws

5. Zbudowanie paczki `ur5_vision_control`:

    colcon build --packages-select ur5_vision_control

6. Załadowanie zbudowanego środowiska do terminala:

    source ~/ros2_ws/install/setup.bash

---

## 3. Jednorazowa konfiguracja URCaps w symulatorze URSim

Aby symulator URSim mógł odbierać komendy ruchu z ROS 2, musi mieć skonfigurowany dodatek **External Control URCap**:

1. Uruchom kontener z symulatorem URSim dla modelu UR5:

    ros2 run ur_client_library start_ursim.sh -m ur5

2. Otwórz w przeglądarce adres `[http://192.168.56.101:6080/vnc.html](http://192.168.56.101:6080/vnc.html)`.
3. W prawym górnym rogu panelu wejdź w **Hamburger Menu (≡) -> Settings -> System -> URCaps** i upewnij się, że na liście znajduje się **External Control**.
4. Przejdź do zakładki **Installation -> URCaps -> External Control** i ustaw:
   * **Host IP:** `192.168.56.1` (lub adres IP hosta z `hostname -I`),
   * **Custom port:** `50002`.
5. Przejdź do zakładki **Program -> URCaps**, dodaj bloczek **External Control** do drzewa programu i zapisz program (np. jako `ros_control.urp`).

---

## 4. Kolejność uruchamiania systemu

Uruchomienie całego układu wymaga **2 kroków** w dwóch osobnych terminalach:

1. **Terminal 1 – uruchomienie symulatora URSim i włączenie robota:**

    ros2 run ur_client_library start_ursim.sh -m ur5

   * Otwórz w przeglądarce `[http://192.168.56.101:6080/vnc.html](http://192.168.56.101:6080/vnc.html)`.
   * Kliknij czerwony przycisk zasilania w lewym dolnym rogu -> **ON** -> **START** (kontrolka zmieni kolor na zielony `Normal`).
   * W zakładce **Program** wczytaj program z bloczkiem **External Control** i naciśnij **Play** na dole ekranu.

2. **Terminal 2 – uruchomienie sterownika ROS 2, RViz oraz węzłów projektu:**

    ros2 launch ur5_vision_control ur5_vision.launch.py

   *(W przypadku uruchomienia na fizycznym robocie UR5 podaj jego adres IP: `ros2 launch ur5_vision_control ur5_vision.launch.py robot_ip:=<ADRES_IP_ROBOTA>`.)*

---

## 5. Krótki opis działania

System składa się z trzech współpracujących warstw komunikujących się poprzez tematy (topics) ROS 2:

* **Moduł wizyjny (`camera_node`):** otwiera okno podglądu obrazu (`camera`) w OpenCV i nasłuchuje kliknięć lewym przyciskiem myszy. Po kliknięciu rysuje zielony znacznik oraz publikuje współrzędne `(x, y)` na temat **`/point`** (`geometry_msgs/msg/Point`).
* **Moduł decyzyjny i generator trajektorii (`ur5_controller_node`):** subskrybuje **`/point`** oraz **`/joint_states`**. Porównuje współrzędną pionową `Y` kliknięcia z połową wysokości okna: kliknięcie w górną połowę wyznacza obrót podstawy (`shoulder_pan_joint`) w prawo (`+1.8 rad`), a w dolną – w lewo (`-1.8 rad`), przy zachowaniu aktualnego położenia pozostałych 5 przegubów. Czas przejazdu obliczany jest proporcjonalnie do odległości kątowej (stała prędkość `0.6 rad/s`), a wynikowa trajektoria `trajectory_msgs/msg/JointTrajectory` publikowana jest na temat **`/joint_trajectory_controller/joint_trajectory`**.
* **Warstwa wykonawcza (`ur_robot_driver` + URSim / UR5):** kontroler `joint_trajectory_controller` przekazuje zadaną trajektorię poprzez interfejs zwrotny (`External Control` na porcie `50002`) do symulatora URSim lub fizycznego robota UR5, a bieżąca pozycja ramienia jest wizualizowana w **RViz**.
