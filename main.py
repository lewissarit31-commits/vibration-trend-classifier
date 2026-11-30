import json
import math
import os
from pathlib import Path


def median(values):
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def percentile_80(values):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(0.8 * len(ordered)))]


def rolling(values, reducer):
    return [
        reducer(values[max(0, i - 4):min(len(values), i + 5)])
        for i in range(len(values))
    ]


def quarter_medians(values):
    quarter = max(3, len(values) // 4)
    return median(values[:quarter]), median(values[-quarter:])


def midpoint_crossing(levels, times, threshold, confirmation_threshold, rising):
    for i in range(1, len(levels) - 3):
        crossed = levels[i] >= threshold if rising else levels[i] <= threshold
        confirmed = all(
            level >= confirmation_threshold if rising else level <= confirmation_threshold
            for level in levels[i + 1:i + 4]
        )
        if crossed and confirmed:
            return (times[i - 1] + times[i]) / 2
    return None


def split_scan(values):
    best_score = -1.0
    best_split = 1
    count = len(values)
    for split in range(1, count):
        difference = abs(median(values[split:]) - median(values[:split]))
        score = difference * math.sqrt(split * (count - split) / count)
        if score > best_score:
            best_score = score
            best_split = split
    return best_score, best_split


def classify(timestamps, values):
    if len(timestamps) != len(values):
        raise ValueError("timestamps and values must have the same length")
    if any(
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        for value in timestamps
    ):
        raise ValueError("timestamps must be finite numbers")
    if any(
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
        for value in values
    ):
        raise ValueError("values must be finite positive numbers")

    samples = sorted(zip(timestamps, values), key=lambda sample: sample[0])
    if not samples:
        return "insufficient_data", None

    times = [float(time) for time, _ in samples]
    logs = [math.log10(value) for _, value in samples]
    total_span = times[-1] - times[0]

    ordered_logs = sorted(logs)
    overall_median = median(logs)
    largest_gap = None
    for i in range(len(ordered_logs) - 1):
        gap = ordered_logs[i + 1] - ordered_logs[i]
        if gap >= 0.5 and ordered_logs[i + 1] <= overall_median + 0.3:
            if largest_gap is None or gap > largest_gap[0]:
                largest_gap = (gap, ordered_logs[i])

    if largest_gap is None:
        active = list(zip(times, logs))
    else:
        floor = largest_gap[1]
        active = [(time, value) for time, value in zip(times, logs) if value > floor]

    if not active:
        return "insufficient_data", None
    active_times = [time for time, _ in active]
    active_values = [value for _, value in active]
    active_span = active_times[-1] - active_times[0]
    if (
        len(active) < 15
        or active_span < 14
        or active_span < 0.5 * total_span
    ):
        return "insufficient_data", None

    levels = rolling(active_values, percentile_80)
    baseline_start, baseline_end = quarter_medians(levels)
    peak = max(levels)
    peak_index = levels.index(peak)
    net_change = baseline_end - baseline_start

    peak_rise = peak - baseline_start
    if (
        peak_rise >= 0.20
        and net_change <= 0.6 * peak_rise
        and net_change >= -0.1
        and len(levels) - peak_index - 1 >= 5
        and active_times[-1] - active_times[peak_index] >= 7
    ):
        threshold = baseline_start + 0.4 * peak_rise
        onset = None
        for i in range(1, len(levels) - 3):
            if levels[i] >= threshold and all(
                level >= threshold for level in levels[i + 1:i + 4]
            ):
                onset = (active_times[i - 1] + active_times[i]) / 2
                break
        if onset is None:
            onset = active_times[peak_index]
        if sum(time < onset for time in active_times) < 6 or active_times[-1] - onset < 7:
            return "insufficient_data", None
        return "spike_recovery", round(onset, 4)

    split_score, split_index = split_scan(active_values)
    split_onset = (active_times[split_index - 1] + active_times[split_index]) / 2
    if split_score < 0.25 and abs(net_change) < 0.07:
        return "no_change", None

    rising = net_change >= 0
    low_threshold = baseline_start + 0.15 * net_change
    low_confirmation = baseline_start + 0.10 * net_change
    onset = midpoint_crossing(
        levels, active_times, low_threshold, low_confirmation, rising
    )
    if onset is None:
        onset = split_onset

    post_levels = [
        level for time, level in zip(active_times, levels) if time >= onset
    ]
    post_times = [time for time in active_times if time >= onset]
    third = max(2, len(post_levels) // 3)
    if len(post_levels) >= 2:
        post_start = median(post_levels[:third])
        post_end = median(post_levels[-third:])
        duration = post_times[-1] - post_times[0]
        slope = (post_end - post_start) / duration if duration > 0 else 0.0
    else:
        post_start = post_end = slope = 0.0
    post_rise = post_end - post_start

    if net_change > 0 and slope >= 0.006 and post_rise >= 0.20:
        label = "sustained_rise"
        onset_time = onset
    else:
        label = "step_stable"
        medians = rolling(active_values, median)
        start_median, end_median = quarter_medians(medians)
        median_change = end_median - start_median
        midpoint = start_median + 0.5 * median_change
        confirmation = start_median + 0.3 * median_change
        median_onset = midpoint_crossing(
            medians,
            active_times,
            midpoint,
            confirmation,
            median_change >= 0,
        )
        onset_time = split_onset if median_onset is None else median_onset

    if (
        sum(time < onset_time for time in active_times) < 6
        or active_times[-1] - onset_time < 7
    ):
        return "insufficient_data", None
    return label, round(onset_time, 4)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not input_dir or not output_dir:
        raise RuntimeError("MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR must be set")

    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for source in sorted(input_path.glob("*.in")):
        with source.open(encoding="utf-8") as file:
            data = json.loads(file.readline())
        label, onset_time = classify(data["timestamps"], data["values"])
        destination = output_path / f"{source.stem}.out"
        with destination.open("w", encoding="utf-8") as file:
            file.write(json.dumps({"label": label, "onset_time": onset_time}) + "\n")


if __name__ == "__main__":
    main()
