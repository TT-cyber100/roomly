
import math
import os
import threading
import time
import urllib.request

try:
    import cv2
except ImportError:
    cv2 = None
try:
    import mediapipe
except ImportError:
    mediapipe = None

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'hand_landmarker.task')
MODEL_URL = ('https://storage.googleapis.com/mediapipe-models/hand_landmarker/'
             'hand_landmarker/float16/latest/hand_landmarker.task')
PINCH_START = 0.30     
PINCH_END = 0.50       

def landmarkDistance(point1, point2):
    return math.hypot(point1.x - point2.x, point1.y - point2.y)

class HandTracker:
    def __init__(self):
        self.handX = None
        self.handY = None
        self.isPinching = False
        self.isRunning = False
        self.isCameraOn = False
        self.message = ''

    def isSupported(self):
        return cv2 != None and mediapipe != None

    def start(self):
        if self.isRunning:
            return
        if not self.isSupported():
            self.message = 'Install opencv-python and mediapipe for hand control'
            return
        self.isRunning = True
        self.message = 'Starting camera...'
        thread = threading.Thread(target=self.run, daemon=True) # create a thread, deamon = True means close when main closes
        thread.start() # run self.run() in another thread

    def stop(self):
        self.isRunning = False

    def makeDetector(self):

####################exempt code below(installing mediapipe)############################
        # returns a function: (rgb picture, time in ms) -> hand points or None
        if hasattr(mediapipe, 'solutions'):              # old MediaPipe (0.x)
            hands = mediapipe.solutions.hands.Hands(
                max_num_hands=1, min_detection_confidence=0.6,
                min_tracking_confidence=0.5)
            def detect(rgbFrame, timestampMs):
                result = hands.process(rgbFrame)
                if result.multi_hand_landmarks:
                    return result.multi_hand_landmarks[0].landmark
                return None
            return detect, hands.close

        if not os.path.exists(MODEL_PATH):               # new MediaPipe: Tasks API
            self.message = 'Downloading hand model...'
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
####################exempt code above(installing mediapipe)############################


        vision = mediapipe.tasks.vision
        options = vision.HandLandmarkerOptions(
            base_options=mediapipe.tasks.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.6,
            min_tracking_confidence=0.5)
        landmarker = vision.HandLandmarker.create_from_options(options) # making a hand detector from model file and settings


        def detect(rgbFrame, timestampMs):
            image = mediapipe.Image(image_format=mediapipe.ImageFormat.SRGB,
                                    data=rgbFrame)
            result = landmarker.detect_for_video(image, timestampMs)
            if len(result.hand_landmarks) > 0:
                return result.hand_landmarks[0] # return 21 points of one hand
            else:
                return None

        return detect, landmarker.close

    def run(self):
        try:
            detect, closeDetector = self.makeDetector()
        except Exception:
            self.message = ('Hand model missing: download hand_landmarker.task '
                            'into the project folder')
            self.isRunning = False
            return
        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            self.message = 'Camera not allowed or not found'
            closeDetector()
            self.isRunning = False
            return
        self.isCameraOn = True
        self.message = 'Pinch to grab, open your fingers to drop'
        lastTimestamp = 0
        while self.isRunning:
            isOk, frame = camera.read()
            if not isOk:
                time.sleep(0.01)
                continue
            frame = cv2.flip(frame, 1)                       
            rgbFrame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) 
            timestampMs = max(lastTimestamp + 1, int(time.monotonic() * 1000))
            lastTimestamp = timestampMs                      
            points = detect(rgbFrame, timestampMs)
            if points != None:
                thumbTip, indexTip = points[4], points[8]
                wrist, middleBase = points[0], points[9]
                self.handX = (thumbTip.x + indexTip.x) / 2
                self.handY = (thumbTip.y + indexTip.y) / 2
                handSize = max(landmarkDistance(wrist, middleBase), 0.01) 
                pinchRatio = landmarkDistance(thumbTip, indexTip) / handSize 
                if self.isPinching:
                    self.isPinching = pinchRatio < PINCH_END 
                else:
                    self.isPinching = pinchRatio < PINCH_START 
            else:
                self.handX = None
                self.handY = None
                self.isPinching = False
        closeDetector()
        camera.release()
        self.isCameraOn = False
        self.handX = None
        self.handY = None
        self.isPinching = False

