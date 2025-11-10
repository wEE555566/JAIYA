import cv2
import mediapipe as mp

mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
cap = cv2.VideoCapture(0)

def is_hand_near_mouth(landmarks):
    # ปาก = NOSE หรือ MOUTH landmark (landmark 0 หรือ 9)
    mouth = landmarks[0]
    right_hand = landmarks[16]  # Right wrist
    left_hand = landmarks[15]   # Left wrist

    def dist(p1, p2):
        return ((p1.x - p2.x)**2 + (p1.y - p2.y)**2)**0.5

    return dist(mouth, right_hand) < 0.1 or dist(mouth, left_hand) < 0.1

count = 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(image)

    if results.pose_landmarks:
        if is_hand_near_mouth(results.pose_landmarks.landmark):
            count += 1
            if count > 10:  # ถ้าท่าซ้ำกันหลายเฟรม
                print("💊 กำลังกินยา")
        else:
            count = 0

    cv2.imshow("frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()