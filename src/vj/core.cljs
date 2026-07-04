(ns vj.core
  (:require [quil.core :as q :include-macros true]
            [quil.middlewares :as m]))

(def cols 80) (def rows 60)
(def rules [[[2 3] [3 3]] [[1 3] [3 4]] [[2 2] [3 3]] [[1 2] [3 3]] [[2 4] [3 3]] [[1 3] [1 3]]])
(def pal [[255 215 0] [0 255 200] [255 80 120] [200 120 255] [0 200 255] [100 255 100]])

(defn random-grid []
  (vec (repeatedly rows #(vec (repeatedly cols #(if (< (rand) 0.35) 1 0))))))

(def app (atom {:grid (random-grid) :rule 0 :speed 6 :gen 0 :k 0 :sym false :pause false}))

(defn count-n [g r c]
  (reduce + (for [[dx dy] [[-1 -1] [-1 0] [-1 1] [0 -1] [0 1] [1 -1] [1 0] [1 1]]]
              (get-in g [(mod (+ r dx) rows) (mod (+ c dy) cols)]))))

(defn next-gen [g ri]
  (let [[[s b]] [(nth rules ri)] ss (set s) bs (set b)]
    (vec (for [i (range rows)]
      (vec (for [j (range cols)]
        (let [n (count-n g i j) a (= 1 (get-in g [i j]))]
          (if (if a (ss n) (bs n)) 1 0))))))))

(defn setup [] (q/frame-rate 30))

(defn draw []
  (let [{:keys [grid rule speed gen k sym pause]} @app
        cw (/ (q/width) cols) rh (/ (q/height) rows)]
    (q/background 0 0 12)
    (when-not pause
      (when (zero? (mod (q/frame-count) (- 21 speed)))
        (swap! app assoc :grid (next-gen grid rule) :gen (inc gen))))
    (doseq [i (range rows) j (range cols)]
      (when (= 1 (get-in grid [i j]))
        (let [c (nth pal (mod (+ i j gen k) (count pal)))]
          (apply q/fill c)
          (q/rect (* j cw) (* i rh) cw rh))))))

(defn key-pressed []
  (case (q/key-as-keyword)
    :left  (swap! app update :speed #(max 1 (dec %)))
    :right (swap! app update :speed #(min 20 (inc %)))
    :r     (swap! app assoc :grid (random-grid) :gen 0)
    :space (swap! app update :rule #(mod (inc %) (count rules)))
    :c     (swap! app update :k #(mod (inc %) (count pal)))
    :s     (swap! app update :sym not)
    :p     (swap! app update :pause not)
    nil))

(defn init []
  (q/defsketch vj-gol :host "body" :size [800 600]
    :setup setup :draw draw :key-pressed key-pressed
    :middlewares [m/fun-mode] :features [:resizable]))
