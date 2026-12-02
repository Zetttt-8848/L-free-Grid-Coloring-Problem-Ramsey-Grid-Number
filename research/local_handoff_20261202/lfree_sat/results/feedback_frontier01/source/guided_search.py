"""Alternate weighted recoloring and assumption SAT, with learned core feedback.

For unrestricted F, an UNSAT assumption core {(v,a)} entails the nogood
OR(color[v] != a). These exact assignments become soft local-search penalties.
Timeouts yield no core. Frozen colors are never permanent formula clauses.
This is a heuristic composition of established methods, not an UNSAT proof.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time

from pysat.solvers import Solver
from core_feedback_fast import CoreFeedback
from local_search import _State, _initial_colors, ANCHORS, ORIENTATION
from solver import Encoding


def cover_bad_triples(state, rng):
    """Release a greedy hitting set, so no wholly frozen geometric L is bad."""
    pending = [set(state.triples[i]) for i in state.bad]
    released = set()
    while pending:
        counts = Counter(v for triple in pending for v in triple)
        maximum = max(counts.values())
        v = rng.choice(sorted(v for v, score in counts.items() if score == maximum))
        released.add(v)
        pending = [triple for triple in pending if v not in triple]
    assert all(released.intersection(state.triples[i]) for i in state.bad)
    return released


def decode_core(core, assumptions, n):
    """Reject fabricated, malformed, negative or non-assumption core literals."""
    if not core:
        raise ValueError("empty core must be handled as uncertified global UNSAT")
    allowed = set(assumptions)
    if any(type(lit) is not int or lit <= 0 or lit > 3*n*n or lit not in allowed
           for lit in core):
        raise ValueError("core must contain positive frozen assumption literals")
    assignments = tuple(sorted({((lit-1)//3, (lit-1)%3) for lit in core}))
    if len({v for v, _ in assignments}) != len(assignments):
        raise ValueError("core contains contradictory colors for a cell")
    return assignments


def run_guided(n, input_grid, *, seed=0, mode="feedback", solver_name="g4",
               epochs=100, epoch_steps=5000, sat_calls=16, conflicts=1000,
               seconds=10., anchor="random", noise=.05, weight_interval=1000,
               core_weight=8, core_probability=.35, max_cores=512,
               checkpoint_path=None):
    """Same candidate initialization and local/SAT schedule for both ablations.

    no_feedback still extracts/logs cores and uses them to relax the current
    SAT neighborhood, but never exposes them to local move selection. local
    omits SAT completely. A wall limit is cooperative; use an outer process
    cap as a backstop for backend calls. A snapshot is written every epoch.
    """
    for name, value, lower in (("n",n,1),("epochs",epochs,1),
            ("epoch_steps",epoch_steps,0),("sat_calls",sat_calls,1),
            ("conflicts",conflicts,1),("weight_interval",weight_interval,0),
            ("core_weight",core_weight,1),("max_cores",max_cores,1)):
        if type(value) is not int or value < lower:
            raise ValueError(f"{name} must be an integer >= {lower}")
    if mode not in ("feedback", "no_feedback", "local"):
        raise ValueError("unknown mode")
    if solver_name not in ("g4", "cadical195"):
        raise ValueError("supported solvers: g4, cadical195")
    if type(seed) is not int or anchor not in (*ANCHORS,"random"):
        raise ValueError("invalid seed or anchor")
    for name,value,lower,upper in (("seconds",seconds,0,float("inf")),
                                   ("noise",noise,0,1),
                                   ("core_probability",core_probability,0,1)):
        if type(value) not in (int,float) or not math.isfinite(value) or not lower <= value <= upper:
            raise ValueError(f"invalid {name}")
    if seconds <= 0:
        raise ValueError("seconds must be positive")
    started = time.perf_counter()
    initial,selected,offset,source_n = _initial_colors(n,input_grid,anchor,random.Random(seed))
    state = _State(n,initial)
    feedback = CoreFeedback(initial,max_cores=max_cores,max_weight=64,weight=core_weight)
    move_rng = random.Random(seed ^ 0xA11CE)
    core_rng = random.Random(seed ^ 0xC0FE)
    repair_rng = random.Random(seed ^ 0x5A7)
    best_colors,best_count,best_step = initial[:],len(state.bad),0
    steps=0
    all_cores=[]
    core_ids={}
    trace=[]
    counts={"sat_calls":0,"unsat_calls":0,"budget_calls":0,
            "core_guided_moves":0,"score_changed_moves":0,"core_weight_updates":0,
            "repeated_cores":0}
    timings={"local_seconds":0.,"sat_seconds":0.}
    enc=Encoding(n,amo=True,symmetry="none",order="row",seed=seed)
    status="RUNNING"
    last_phase="initial"
    last_saved=-float("inf")

    def save(force=False):
        nonlocal last_saved
        if not force and time.perf_counter()-last_saved < .5:
            return None
        grid=[best_colors[r*n:(r+1)*n] for r in range(n)]
        data={"method":"alternating_local_sat_core_feedback","mode":mode,
              "status":status,"n":n,"k":3,"orientation":ORIENTATION,
              "seed":seed,"source_n":source_n,"anchor":selected,"offset":offset,
              "source_grid_sha256":hashlib.sha256(json.dumps(input_grid,separators=(",",":")).encode()).hexdigest(),
              "solver":solver_name,"epochs_requested":epochs,"epochs_completed":len(trace),
              "epoch_steps":epoch_steps,"sat_calls_per_epoch":sat_calls,
              "conflicts_per_call":conflicts,"seconds_requested":seconds,
              "noise":noise,"weight_interval":weight_interval,"core_weight":core_weight,
              "core_probability":core_probability,"max_cores":max_cores,
              "initial_violations":sum(initial[a]==initial[b]==initial[c] for a,b,c in state.triples),
              "best_violations":best_count,"final_local_violations":len(state.bad),
              "steps":steps,"best_step":best_step,"grid":grid,"trace":trace,
              "cores":all_cores,"unique_cores":len(all_cores),
              "active_feedback_cores":len(feedback.cores),
              "feedback_violated_cores":len(feedback.bad),"active_phase":last_phase,
              "same_solver_all_epochs":True,"permanent_source_clauses":0,
              "all_cells_mutable":True,"nonexistence_certified":False,
              "independently_verified":False,"elapsed_seconds":time.perf_counter()-started,
              "checkpoint_interval_seconds":.5,
              **counts,**timings,
              "scope_note":"Core penalties guide a heuristic. Residuals and timeouts do not prove nonexistence. A zero residual requires the separate verifier."}
        if checkpoint_path is not None:
            path=Path(checkpoint_path)
            path.parent.mkdir(parents=True,exist_ok=True)
            tmp=path.with_suffix(path.suffix+".tmp")
            tmp.write_text(json.dumps(data,separators=(",",":")),encoding="utf-8")
            tmp.replace(path)
        last_saved=time.perf_counter()
        return data

    save()
    previous_core_ids=set()
    with Solver(name=solver_name,bootstrap_with=enc.clauses) as sat:
        for epoch in range(epochs):
            if not state.bad or time.perf_counter()-started >= seconds:
                break
            epoch_record={"epoch":epoch,"before_violations":len(state.bad),"calls":[]}
            start_local=time.perf_counter()
            start_steps=steps
            guided_before=counts["core_guided_moves"]
            score_before=counts["score_changed_moves"]
            for _ in range(epoch_steps):
                if not state.bad or (steps % 256 == 0 and time.perf_counter()-started >= seconds):
                    break
                # Separate RNG keeps the no-core local path identical in all arms.
                if mode=="feedback" and feedback.bad and core_rng.random()<core_probability:
                    moves=feedback.candidate_moves(core_rng)
                    counts["core_guided_moves"]+=1
                else:
                    triple=state.triples[move_rng.choice(state.bad)]
                    moves=[(v,a) for v in triple for a in range(3) if a!=state.colors[v]]
                if move_rng.random()<noise:
                    cell,color=move_rng.choice(moves)
                else:
                    base=[state.cost[v][a]-state.cost[v][state.colors[v]] for v,a in moves]
                    deltas=[d+feedback.delta(v,a) for (v,a),d in zip(moves,base)] if mode=="feedback" else base
                    best=min(deltas)
                    choices=[m for m,d in zip(moves,deltas) if d==best]
                    if mode=="feedback" and set(choices)!={m for m,d in zip(moves,base) if d==min(base)}:
                        counts["score_changed_moves"]+=1
                    cell,color=move_rng.choice(choices)
                old=state.colors[cell]
                if mode=="feedback":
                    feedback.recolor(cell,old,color)
                state.recolor(cell,color)
                steps+=1
                if len(state.bad)<best_count:
                    best_colors,best_count,best_step=state.colors[:],len(state.bad),steps
                if weight_interval and steps % weight_interval==0 and state.bad:
                    state.reweight()
            timings["local_seconds"]+=time.perf_counter()-start_local
            epoch_record.update({"local_steps":steps-start_steps,"after_local_violations":len(state.bad),
                "core_guided_moves":counts["core_guided_moves"]-guided_before,
                "score_changed_moves":counts["score_changed_moves"]-score_before,
                "previous_epoch_cores":len(previous_core_ids),
                "previous_cores_still_matched":sum(all(state.colors[v]==a for v,a in all_cores[i])
                                                    for i in previous_core_ids)})
            previous_core_ids=set()
            last_phase="after_local"
            if not state.bad:
                if any(all(state.colors[v]==a for v,a in core) for core in all_cores):
                    raise RuntimeError("a valid coloring violates a learned core")
                status="SAT_REQUIRES_INDEPENDENT_VERIFICATION"
                epoch_record["solution_source"]="local"
            elif mode!="local" and time.perf_counter()-started < seconds:
                released=cover_bad_triples(state,repair_rng)
                # Release choices depend on geometry/cores, not on feedback penalties.
                for attempt in range(sat_calls):
                    if time.perf_counter()-started >= seconds:
                        break
                    assumptions=[v*3+color+1 for v,color in enumerate(state.colors) if v not in released]
                    sat.set_phases([v*3+a+1 if a==color else -(v*3+a+1)
                                    for v,color in enumerate(state.colors) for a in range(3)])
                    sat.conf_budget(conflicts)
                    before=sat.accum_stats()
                    t=time.perf_counter()
                    answer=sat.solve_limited(assumptions=assumptions)
                    elapsed=time.perf_counter()-t
                    timings["sat_seconds"]+=elapsed
                    counts["sat_calls"]+=1
                    stats=sat.accum_stats()
                    rec={"attempt":attempt,"frozen":len(assumptions),"released":sorted(released),
                         "seconds":elapsed,"stats_delta":{k:stats[k]-before.get(k,0) for k in stats}}
                    if answer is True:
                        model=enc.decode(sat.get_model())
                        best_colors=[c for row in model for c in row]
                        best_count=0
                        best_step=steps
                        status="SAT_REQUIRES_INDEPENDENT_VERIFICATION"
                        rec["outcome"]="SAT"
                    elif answer is False:
                        counts["unsat_calls"]+=1
                        core=sat.get_core()
                        if not core:
                            status="SOLVER_UNSAT_UNCERTIFIED"
                            rec["outcome"]="EMPTY_CORE_UNCERTIFIED"
                        else:
                            assignments=decode_core(core,assumptions,n)
                            if not all(state.colors[v]==a for v,a in assignments):
                                raise RuntimeError("core does not match current candidate")
                            if assignments not in core_ids:
                                core_ids[assignments]=len(all_cores)
                                all_cores.append([list(pair) for pair in assignments])
                            else:
                                counts["repeated_cores"]+=1
                            previous_core_ids.add(core_ids[assignments])
                            rec.update({"outcome":"FROZEN_UNSAT","core_id":core_ids[assignments],
                                        "core_size":len(assignments)})
                            if mode=="feedback":
                                counts["core_weight_updates"]+=int(feedback.add(assignments))
                            # At least one core assignment must be thawed. Prioritize
                            # a cell with many currently pressured neighbors, random ties.
                            scores={v:sum(state.cost[v])-2*state.cost[v][state.colors[v]] for v,_ in assignments}
                            high=max(scores.values())
                            chosen=repair_rng.choice(sorted(v for v,score in scores.items() if score==high))
                            released.add(chosen)
                            rec["core_release"]=chosen
                    else:
                        counts["budget_calls"]+=1
                        rec["outcome"]="BUDGET"
                    epoch_record["calls"].append(rec)
                    if answer is not False or status!="RUNNING":
                        break
            epoch_record["best_violations"]=best_count
            trace.append(epoch_record)
            last_phase="epoch_complete"
            save()
            if status!="RUNNING":
                break
        stats=sat.accum_stats()
    if status=="RUNNING":
        status="SAT_REQUIRES_INDEPENDENT_VERIFICATION" if best_count==0 else "NO_WITNESS_WITHIN_BUDGET"
    result=save(True)
    result["stats_cumulative"]=stats
    if checkpoint_path is not None:
        path=Path(checkpoint_path)
        tmp=path.with_suffix(path.suffix+".tmp")
        tmp.write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")
        tmp.replace(path)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n",type=int,required=True)
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--seed",type=int,default=0)
    p.add_argument("--mode",choices=("feedback","no_feedback","local"),default="feedback")
    p.add_argument("--solver",choices=("g4","cadical195"),default="g4")
    p.add_argument("--epochs",type=int,default=1000)
    p.add_argument("--epoch-steps",type=int,default=5000)
    p.add_argument("--sat-calls",type=int,default=16)
    p.add_argument("--conflicts",type=int,default=1000)
    p.add_argument("--seconds",type=float,default=10)
    p.add_argument("--anchor",choices=(*ANCHORS,"random"),default="random")
    p.add_argument("--core-weight",type=int,default=8)
    a=p.parse_args()
    data=json.loads(a.input.read_text(encoding="utf-8-sig"))
    if data.get("orientation",ORIENTATION)!=ORIENTATION:
        p.error("orientation mismatch")
    result=run_guided(a.n,data["grid"],seed=a.seed,mode=a.mode,solver_name=a.solver,
                      epochs=a.epochs,epoch_steps=a.epoch_steps,sat_calls=a.sat_calls,
                      conflicts=a.conflicts,seconds=a.seconds,anchor=a.anchor,
                      core_weight=a.core_weight,checkpoint_path=a.output)
    print(json.dumps({k:result[k] for k in ("status","mode","best_violations","steps",
                        "unique_cores","core_guided_moves","score_changed_moves","elapsed_seconds")}))


if __name__=="__main__":
    main()
