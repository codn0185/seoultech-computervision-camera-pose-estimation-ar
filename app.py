from modules.camera_calibration import CameraCalibration
from modules.ar_simulation import ARSimulation


def main():
    camera_calibration_app = CameraCalibration()
    ar_simulation_app = ARSimulation()
    while True:
        print("\n\n")
        print("===== Select Option =====")
        print("0: Exit Program")
        print("1: Camera Calibration")
        print("2: AR Simulation")
        print("=========================")
        option = int(input("Option: "))

        match (option):
            case 0:
                print("Program Exited")
                break
            case 1:
                print("Program Running: Camera Calibration")
                camera_calibration_app.run()
            case 2:
                print("Program Running: AR Simulation")
                ar_simulation_app.run()
            case _:
                print(f"Invalid Option Selected: {option}")


if __name__ == "__main__":
    main()
