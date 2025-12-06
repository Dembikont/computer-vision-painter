import cv2
import pyautogui
import mediapipe as mp
import ctypes


def isFist(hand_landmarks):
    fingers_tips = [8, 12, 16, 20]
    fingers_pips = [6, 10, 14, 18]

    for tip, pip in zip(fingers_tips, fingers_pips):
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
            return False
    return True


hdc = ctypes.windll.user32.GetDC(0)
cap = cv2.VideoCapture(0)
mpHands = mp.solutions.hands
hands = mpHands.Hands(False, 2, 1, 0.5, 0.5)

prev_x, prev_y = None, None
drawing = False

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    h, w, c = img.shape

    results = hands.process(imgRGB)

    isLeftFist = False
    right_index_x = None
    right_index_y = None

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            idx = results.multi_hand_landmarks.index(hand_landmarks)
            handType = results.multi_handedness[idx].classification[0].label

            if handType == "Left":
                if isFist(hand_landmarks):
                    isLeftFist = True
                    cv2.putText(img, "LEFT: FIST", (10, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            elif handType == "Right":
                index_tip = hand_landmarks.landmark[8]
                cx, cy = int(index_tip.x * w), int(index_tip.y * h)

                cv2.circle(img, (cx, cy), 10, (0, 255, 0), cv2.FILLED)
                cv2.putText(img, "RIGHT: INDEX", (10, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                screen_width, screen_height = pyautogui.size()
                right_index_x = int(index_tip.x * screen_width)
                right_index_y = int(index_tip.y * screen_height)

    if isLeftFist and right_index_x is not None:
        drawing = True

        pyautogui.moveTo(right_index_x, right_index_y)

        if prev_x is not None and prev_y is not None:
            ctypes.windll.gdi32.MoveToEx(hdc, prev_x, prev_y, None)
            ctypes.windll.gdi32.LineTo(hdc, right_index_x, right_index_y)

        prev_x, prev_y = right_index_x, right_index_y

        cv2.putText(img, "DRAWING", (w // 2, h // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 0, 0), 3)

    else:
        if drawing:
            print("Рисование прервано!")

        drawing = False

    cv2.imshow('capture', img)

    if cv2.waitKey(1) & 0xff == ord('q'):
        break

ctypes.windll.user32.ReleaseDC(0, hdc)
cap.release()
cv2.destroyAllWindows()