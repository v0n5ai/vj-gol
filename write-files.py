#!/usr/bin/env python3
"""Build: shadow-cljs compile app"""
import os, subprocess, sys

root = "/mnt/c/Users/dance/Documents/MEGA/functional-develop/vj-gol"
os.makedirs(f"{root}/src/vj", exist_ok=True)
os.makedirs(f"{root}/public", exist_ok=True)
os.chdir(root)

files = {}

files["package.json"] = json.dumps({
  "name": "vj-gol",
  "devDependencies": {
    "shadow-cljs": "^2.28.0"
  },
  "dependencies": {
    "quil": "^4.5.0",
    "three": "^0.160.0"
  }
}, indent=2)

files["shadow-cljs.edn"] = """\
{:source-paths ["src"]
 :dependencies [[quil "4.5.0"]]
 :builds {:app {:target :browser
                :output-dir "public/js"
                :asset-path "/js"
                :modules {:main {:init-fn vj.core/init}}
                :devtools {:after-load vj.core/reload}}}}
"""

files["index.html"] = """\
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>VJ GoL</title>
<style>
*{margin:0;padding:0;background:#0a0a0f;overflow:hidden}
canvas{display:block;width:100vw;height:100vh}
#info{position:fixed;bottom:12px;left:12px;color:#333;font:12px monospace;pointer-events:none}
</style>
</head>
<body>
<div id="info">←→速度  ↑↓世代  Space:rule  R:reset  C:color  S:symmetry</div>
<script src="/js/main.js"></script>
</body>
</html>"""

files["src/vj/core.cljs"] = """\
(ns vj.core
  (:require [quil.core :as q :include-macros true]
            [quil.middlewares :as m]))

;; ── Cellular Automaton ──
(def cols 80) (def rows 60)
(def cell-size 10)
(def rules [[2 3] [3 3]  ;; Conway
            [1 3] [3 4]  ;; HighLife
            [2 2] [3 3]  ;; 2x2
            [1 2] [3 3]  ;; Seeds
            [2 4] [3 3]  ;; Maze
            [2 3] [3 3]  ;; Day&Night (mirrored)
            ])

(def palette [[255 215 0]    ;; gold
              [0 255 200]    ;; cyan
              [255 80 120]   ;; pink
              [200 120 255]  ;; violet
              [0 200 255]    ;; blue
              [255 200 50]   ;; yellow
              [100 255 100]  ;; green
              [255 100 100]  ;; red
              ])

(defn random-grid [] (vec (repeatedly rows #(vec (repeatedly cols #(if (< (rand) 0.35) 1 0))))))

;; ── State ──
(def state (atom {:grid (random-grid)
                  :rule 0 :speed 5 :generation 0
                  :color-idx 0 :symmetry false :paused false}))

(defn count-neighbors [grid r c]
  (let [d [[-1 -1] [-1 0] [-1 1] [0 -1] [0 1] [1 -1] [1 0] [1 1]]]
    (reduce + (for [[dr dc] d]
      (get-in grid [(mod (+ r dr) rows) (mod (+ c dc) cols)])))))

(defn next-gen [grid rule-idx]
  (let [[birth survive] (nth rules rule-idx)
        birth-set (set birth)
        survive-set (set survive)
        r (count grid) c (count (first grid))]
    (vec (for [i (range r)]
      (vec (for [j (range c)]
        (let [n (count-neighbors grid i j)
              alive (= 1 (get-in grid [i j]))]
          (if (if alive (survive-set n) (birth-set n)) 1 0))))))))

(defn symmetricize [grid]
  (let [r (count grid) c (count (first grid))]
    (vec (for [i (range r)]
      (vec (for [j (range (/ c 2))]
        (let [v (get-in grid [i j])
              mirror (- c 1 j)]
          v)))))))

;; ── Sketch ──
(defn setup []
  (q/frame-rate 30) (q/color-mode :hsb 360 100 100 1.0))

(defn draw []
  (let [{:keys [grid rule speed generation color-idx symmetry paused]} @state
        pal (nth palette color-idx)]
    (q/background 0 0 10)

    (when (and (zero? (mod (q/frame-count) (max 1 (- 21 speed)))) (not paused))
      (let [ng (next-gen grid rule)]
        (swap! state assoc :grid (if symmetry (symmetricize ng) ng) :generation (inc generation))))

    ;; Render GoL as cells
    (let [w (/ (q/width) cols) h (/ (q/height) rows)
          pal-size (count palette)]
      (doseq [i (range rows) j (range cols)]
        (when (= 1 (get-in grid [i j]))
          (let [age (mod (+ i j generation) (count palette))
                [r g b] (nth palette (mod (+ age color-idx) pal-size))]
            (q/fill r g b)
            (q/rect (* j w) (* i h) w h)))))))

(defn key-pressed []
  (case (q/key-as-keyword)
    :left  (swap! state update :speed #(max 1 (dec %)))
    :right (swap! state update :speed #(min 20 (inc %)))
    :up    (swap! state assoc :grid (next-gen (:grid @state) (:rule @state)))
    :r     (swap! state assoc :grid (random-grid) :generation 0)
    :space (swap! state update :rule #(mod (inc %) (count rules)))
    :c     (swap! state update :color-idx #(mod (inc %) (count palette)))
    :s     (swap! state update :symmetry not)
    :p     (swap! state update :paused not)
    nil))

(defn mouse-clicked []
  (let [w (/ (q/width) cols) h (/ (q/height) rows)
        j (int (/ (q/mouse-x) w)) i (int (/ (q/mouse-y) h))
        grid (:grid @state)
        cur (get-in grid [i j])]
    (swap! state assoc-in [:grid i j] (- 1 cur))))

;; ── Entry ──
(defn init []
  (q/defsketch vj-gol
    :host "body"
    :size [800 600]
    :setup setup
    :draw draw
    :key-pressed key-pressed
    :mouse-clicked mouse-clicked
    :middlewares [m/fun-mode]
    :features [:resizable]))
"""

# Write files
for path, content in files.items():
    with open(path, "w") as f: f.write(content)
    print(f"  {path}")
