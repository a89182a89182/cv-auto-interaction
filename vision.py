# botlib/vision.py
import cv2

def size_modified(width, height, num, order_dir="./order", ow=1080, oh=1920):
    temps = []
    for i in range(num):
        img = cv2.imread(f'{order_dir}/n{i}.png', cv2.IMREAD_COLOR)
        nh, nw = img.shape[:2]
        new_w = int(nw * width / ow)
        new_h = int(nh * height / oh)
        resized = cv2.resize(img, (new_w, new_h))
        temps.append(cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY))
    return temps

def match_one(screenshot_gray, template_gray):
    if (template_gray.shape[0] > screenshot_gray.shape[0] or
        template_gray.shape[1] > screenshot_gray.shape[1]):
        return 0.0, (0, 0)

    res = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    return max_val, max_loc

def calculated(max_loc, shape):
    x0, y0 = max_loc
    h, w = shape[:2]
    return {
        'x': {'left': int(x0), 'center': int(x0 + w/2), 'right': int(x0 + w)},
        'y': {'top': int(y0), 'center': int(y0 + h/2), 'bottom': int(y0 + h)}
    }

def frame_signature(gray):
    small = cv2.resize(gray, (64, 64))
    return int(small.mean())
