import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP : (0, -5),
    pg.K_DOWN : (0, +5),
    pg.K_LEFT : (-5, 0),
    pg.K_RIGHT : (+5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect
    戻り値：タプル(横判定結果、縦判定結果)
    画面内ならTrue、画面外ならFalse
    """
    yoko , tate = True, True
    if rct.left < 0 or WIDTH < rct.right:
        yoko = False  # はみ出ていたらFalseを返す
    if rct.top < 0 or HEIGHT < rct.bottom:
        tate = False  # はみ出ていたらFalseを返す
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    引数：画面全体
    戻り値：ゲームオーバー画面
    5秒経ったら自動でゲーム終了
    """
    gmov = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(gmov, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    gmov.set_alpha(200)
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = WIDTH/2, HEIGHT/2
    gmov.blit(txt, txt_rct)
    kk2_img1 = pg.image.load("fig/8.png")
    kk2_img2 = pg.image.load("fig/8.png")
    gmov.blit(kk2_img1, [330, 290])
    gmov.blit(kk2_img2, [725, 290])
    screen.blit(gmov, [0, 0])
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    戻り値：大きさ変化具合、加速度変化具合のタプル
    mainで作ったbb_imgとは別物扱い
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 1.0),  # キー押下なし
        (+5, 0): pg.transform.ratozoom(kk_img, 180, 1.0),  # 右
        (+5, -5): pg.transform.rotozoom(kk_img, 360 - 45, 1.0),  # 右上
        (0, -5): pg.transform.rotozoom(kk_img, 360 - 90, 1.0),  # 上
        (-5, -5): pg.transform.rotozoom(kk_img, 180 + 45, 1.0),  # 左上
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 1.0),  # 左
        (-5, +5): pg.transform.rotozoom(kk_img, 90 + 45, 1.0),  # 左下
        (0, +5): pg.transform.rotozoom(kk_img, 90, 1.0),  # 下
        (+5, +5): pg.transform.rotozoom(kk_img, 45, 1.0),  # 右下
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 一辺20
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)
    bb_img.set_colorkey((0, 0, 0))  # 四隅の黒を透過
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH) , random.randint(0, HEIGHT)
    clock = pg.time.Clock()
    tmr = 0
    bb_imgs, bb_accs = init_bb_imgs()
    sum_mv = [0, 0]
    vx = +5
    vy = +5
    kk_imgs = get_kk_imgs()

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0])
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return  # ゲームオーバー

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
     
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横方向移動
                sum_mv[1] += mv[1]  # 縦方向移動
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct.move_ip(sum_mv)

        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        yoko, tate = check_bound(bb_rct)
        if not yoko :
            vx *= -1
        if not tate :
            vy *= -1

        avx = vx*bb_accs[min(tmr//500, 9)]
        avy = vy*bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr//500, 9)]
        # bb_rct = bb_img.get_rect()
        bb_rct.move_ip(avx, avy)
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
