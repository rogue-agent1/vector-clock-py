#!/usr/bin/env python3
"""Vector clocks for distributed causality tracking."""
import sys

class VectorClock:
    def __init__(self,node_id,n=3):self.id=node_id;self.clock=[0]*n
    def tick(self):self.clock[self.id]+=1;return tuple(self.clock)
    def send(self):self.tick();return list(self.clock)
    def receive(self,remote):
        self.clock=[max(a,b)for a,b in zip(self.clock,remote)]
        self.tick()
    def __repr__(self):return f"VC({self.clock})"
    @staticmethod
    def happens_before(a,b):
        return all(x<=y for x,y in zip(a,b)) and any(x<y for x,y in zip(a,b))
    @staticmethod
    def concurrent(a,b):
        return not VectorClock.happens_before(a,b) and not VectorClock.happens_before(b,a) and a!=b

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        a,b,c=VectorClock(0,3),VectorClock(1,3),VectorClock(2,3)
        a.tick()  # [1,0,0]
        msg=a.send()  # [2,0,0]
        b.receive(msg)  # [2,1,0] -> tick -> [2,2,0]... wait
        # Actually: receive merges then ticks
        assert b.clock[0]==2 and b.clock[1]>=1
        c.tick()  # [0,0,1]
        # a's [2,0,0] happens before b's [2,2,0]
        assert VectorClock.happens_before([1,0,0],[2,0,0])
        assert not VectorClock.happens_before([2,0,0],[1,0,0])
        assert VectorClock.concurrent([1,0,0],[0,0,1])
        assert not VectorClock.concurrent([1,0,0],[1,0,0])
        print("All tests passed!")
    else:
        a,b=VectorClock(0,2),VectorClock(1,2)
        a.tick();msg=a.send();b.receive(msg)
        print(f"A: {a}, B: {b}")
if __name__=="__main__":main()
