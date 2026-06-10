import cv2
import argparse
import time

def parse_args():
    parser = argparse.ArgumentParser(
        description="Live camera viewer with realtime controls and safe camera switching"
    )
    parser.add_argument(
        "-c", "--camera",
        type=int,
        default=0,
        help="Initial camera index (default: 0)"
    )
    return parser.parse_args()


def open_camera(index):
    cap = cv2.VideoCapture(index, cv2.CAP_AVFOUNDATION)
    if cap.isOpened():
        return cap
    cap.release()
    return None


def draw_hud(frame, text, color=(0, 255, 0)):
    cv2.putText(
        frame,
        text,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        color,
        2,
        cv2.LINE_AA
    )


def main():
    args = parse_args()

    flip_h = False
    flip_v = False

    current_cam = args.camera
    cap = open_camera(current_cam)

    hud_message = f"Cam {current_cam}"
    hud_color = (0, 255, 0)
    hud_timeout = 0

    if cap is None:
        hud_message = f"Cam {current_cam} Unavailable"
        hud_color = (0, 0, 255)

    print("Controls:")
    print("  0–9 → switch camera")
    print("  h → toggle horizontal flip")
    print("  v → toggle vertical flip")
    print("  r → reset flips")
    print("  q → quit")

    while True:
        if cap is not None:
            ret, frame = cap.read()
            if not ret:
                frame = None
        else:
            frame = None

        # Create a fallback frame if camera is unavailable
        if frame is None:
            frame = 255 * (cv2.imread("") if False else None)
            frame = cv2.cvtColor(
                cv2.UMat(480, 640, cv2.CV_8UC3).get(),
                cv2.COLOR_BGR2RGB
            )

        # Apply flips
        if flip_h and flip_v:
            frame = cv2.flip(frame, -1)
        elif flip_h:
            frame = cv2.flip(frame, 1)
        elif flip_v:
            frame = cv2.flip(frame, 0)

        # HUD
        if time.time() < hud_timeout or cap is None:
            draw_hud(frame, hud_message, hud_color)
        else:
            draw_hud(frame, f"Cam {current_cam}", (0, 255, 0))

        cv2.imshow("Camera", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break

        # Flip controls
        elif key == ord('h'):
            flip_h = not flip_h
        elif key == ord('v'):
            flip_v = not flip_v
        elif key == ord('r'):
            flip_h = False
            flip_v = False

        # Camera switching (0–9)
        elif ord('0') <= key <= ord('9'):
            new_cam = key - ord('0')
            new_cap = open_camera(new_cam)

            if new_cap is not None:
                if cap is not None:
                    cap.release()
                cap = new_cap
                current_cam = new_cam
                hud_message = f"Cam {new_cam}"
                hud_color = (0, 255, 0)
            else:
                hud_message = f"Cam {new_cam} Unavailable"
                hud_color = (0, 0, 255)
                hud_timeout = time.time() + 2

    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

