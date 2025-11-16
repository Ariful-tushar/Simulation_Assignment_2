# task2.py
# Hospital simulation with SimPy
# Patient flow: Preparation -> Operating Room -> Recovery

import simpy
import random
import statistics
from collections import defaultdict

# ----------------- Configurable parameters -----------------
RANDOM_SEED = 42              
SIM_TIME = 10000.0             
MONITOR_INTERVAL = 1.0       

NUM_PREPARATION = 3           # Number of preparation rooms
NUM_RECOVERY = 3              # Number of recovery rooms
NUM_OPERATION = 1             # Number of operating rooms

AVG_INTERARRIVAL = 25.0       # Average time between patient arrivals
ANG_PREPARATION = 40.0        # Average preparation time
AVG_OPERATION = 20.0          # Average operating room time
AVG_RECOVERY = 40.0           # Average recovery time
# ---------------------------------------------------------

def patient(env, name, prep_res, op_res, rec_res, stats):
    arrival = env.now
    stats['arrivals'] += 1

    prep_time = random.expovariate(1.0 / ANG_PREPARATION)
    op_time = random.expovariate(1.0 / AVG_OPERATION)
    rec_time = random.expovariate(1.0 / AVG_RECOVERY)

    # --- Preparation ---
    req_time = env.now
    with prep_res.request() as req:
        yield req
        wait_prep = env.now - req_time
        stats['waits_prep'].append(wait_prep)
        yield env.timeout(prep_time)

    # --- Operating Room ---
    req_time = env.now
    with op_res.request() as req:
        yield req
        wait_op = env.now - req_time
        stats['waits_op'].append(wait_op)
        start_busy = env.now
        yield env.timeout(op_time)
        stats['op_busy_time'] += (env.now - start_busy)

    # --- Recovery ---
    req_time = env.now
    with rec_res.request() as req:
        yield req
        wait_rec = env.now - req_time
        stats['waits_rec'].append(wait_rec)
        yield env.timeout(rec_time)

    # Exit
    stats['departures'] += 1
    sojourn = env.now - arrival
    stats['sojourn_times'].append(sojourn)

def patient_generator(env, prep_res, op_res, rec_res, stats):
    i = 0
    while True:
        inter = random.expovariate(1.0 / AVG_INTERARRIVAL)
        yield env.timeout(inter)
        i += 1
        env.process(patient(env, f'Patient-{i}', prep_res, op_res, rec_res, stats))

def monitor(env, prep_res, stats):
    while True:
        qlen = len(prep_res.queue)
        stats['queue_samples'].append((env.now, qlen))
        yield env.timeout(MONITOR_INTERVAL)

def run_simulation():
    random.seed(RANDOM_SEED)
    env = simpy.Environment()

    prep_res = simpy.Resource(env, capacity=NUM_PREPARATION)
    op_res = simpy.Resource(env, capacity=NUM_OPERATION)
    rec_res = simpy.Resource(env, capacity=NUM_RECOVERY)

    stats = defaultdict(lambda: 0)
    stats['waits_prep'] = []
    stats['waits_op'] = []
    stats['waits_rec'] = []
    stats['sojourn_times'] = []
    stats['queue_samples'] = []
    stats['op_busy_time'] = 0.0
    stats['arrivals'] = 0
    stats['departures'] = 0

    env.process(patient_generator(env, prep_res, op_res, rec_res, stats))
    env.process(monitor(env, prep_res, stats))

    env.run(until=SIM_TIME)

    q_values = [q for (t, q) in stats['queue_samples']]
    avg_queue = statistics.mean(q_values) if q_values else 0.0
    utilization_op = stats['op_busy_time'] / SIM_TIME

    results = {
        'arrivals': stats['arrivals'],
        'departures': stats['departures'],
        'avg_queue_prep_sampled': avg_queue,
        'utilization_op': utilization_op,
        'average_wait_prep': statistics.mean(stats['waits_prep']) if stats['waits_prep'] else 0.0,
        'average_wait_op': statistics.mean(stats['waits_op']) if stats['waits_op'] else 0.0,
        'average_wait_rec': statistics.mean(stats['waits_rec']) if stats['waits_rec'] else 0.0,
        'average_sojourn': statistics.mean(stats['sojourn_times']) if stats['sojourn_times'] else 0.0,
    }

    return results

if __name__ == "__main__":
    print("Running simulation with parameters:")
    print(f"Prep rooms: {NUM_PREPARATION}, Operation rooms: {NUM_OPERATION}, Recovery rooms: {NUM_RECOVERY}")
    print(f"Mean interarrival={AVG_INTERARRIVAL}, Prep={ANG_PREPARATION}, Operation={AVG_OPERATION}, Recovery={AVG_RECOVERY}")
    print(f"Simulation time={SIM_TIME}\n")

    results = run_simulation()

    print("---- Results ----")
    for k, v in results.items():
        if isinstance(v, float):
            print(f"{k:25s}: {v:.4f}")
        else:
            print(f"{k:25s}: {v}")
    print("-----------------")

