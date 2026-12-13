# Junction Lab

Would a longer green light help a busy road if it meant making everyone else wait? I built a small Python experiment to compare two timing rules against exactly the same arrivals.

The four approaches take turns. A fixed light stays green for 20 seconds. The adaptive light checks the queue at the start of its turn and gives it 8 to 35 seconds. Both get three seconds of yellow, with no departures during yellow.

## Run a comparison

Python 3.10 or newer runs the simulation with the standard library.

```sh
python junction.py --scenario commute --seed 42 --csv commute.csv
python junction.py --scenario balanced --seed 42
python junction.py --scenario quiet --fixed 15 --seconds 1800
python -m unittest -v
```

The CSV has one row per second per policy. Each row records arrivals, the active lane, the signal phase, the departing vehicle's wait and all four queues after service. Pick a new filename for each run.

## What changes with demand?

These runs use seed 42, 900 seconds and a 20-second fixed green. The commute scenario sends more arrivals from the north. In the balanced scenario, every approach has the same chance of an arrival.

| Demand | Timing | Served | Still waiting | Total delay (vehicle-seconds) | 95th percentile wait (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| Balanced | Fixed | 517 | 21 | 17,835 | 70 |
| Balanced | Adaptive | 513 | 25 | 20,110 | 84 |
| Commute | Fixed | 432 | 132 | 67,407 | 310 |
| Commute | Adaptive | 536 | 28 | 21,379 | 81 |
| Quiet | Fixed | 116 | 1 | 3,533 | 68 |
| Quiet | Adaptive | 117 | 0 | 1,886 | 39 |

The adaptive rule helped with the morning rush in this example. For balanced demand the fixed schedule kept total delay lower. Try changing the seed or the fixed duration to see how stable that comparison is.

Each second, an approach gets zero or one new arrival. At most one vehicle leaves on green. Total delay sums the vehicles left waiting after each second, including unfinished trips. The percentile covers only vehicles that left. These are simulated queues. The model omits turns, pedestrians and travel between intersections.

## Optional video experiment

```sh
python -m pip install -r requirements.txt
python motion.py intersection.mp4 --warmup 30 --min-area 500 > motion.csv
```

Use your own fixed-camera clip. OpenCV learns a background and counts moving regions above the area threshold. A bus can split into several regions and stopped vehicles can blend into the background. I keep these counts separate from the arrivals in the simulation.

## Credits

I adapted the timing formula and OpenCV processing from [Faris Ruknuddin's traffic project](https://github.com/ZephyrusZorro/ai-traffic-signal-optimization/tree/c51d9c55f851e74696d6952f54bf6a0e712c02cd). My version adds repeatable demand scenarios, a fixed-time comparison, queue and delay measurements, CSV export and tests. The [MIT notice](LICENSE) is included.
