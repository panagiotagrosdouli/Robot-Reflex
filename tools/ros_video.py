"""Run real ROS 2 DDS request/reply demo and retain the responses."""
import json,os,signal,subprocess,sys,time
from pathlib import Path
import rclpy
from std_msgs.msg import String

def scenarios():
    import random,math
    rng=random.Random(42);samples=[];truth=0.
    for i in range(36):
        v=.1;truth+=v
        z=[truth+rng.gauss(0,.13) for _ in range(3)]
        if 12<=i<24:z[0]+=3
        samples.append([v,z])
        yield {"samples":samples[:]}, "Injected sensor-0 bias" if 12<=i<24 else "Nominal sensor inputs"

def main():
    rclpy.init()
    node=rclpy.create_node("robot_reflex_video_client")
    responses={}
    def receive(msg):
        r=json.loads(msg.data);responses[r["id"]]=r
    sub=node.create_subscription(String,"/robot_reflex/result",receive,10)
    pub=node.create_publisher(String,"/robot_reflex/request",10)
    proc=subprocess.Popen([sys.executable,"-m","robot_reflex.ros_bridge"])
    frames=[]
    try:
        deadline=time.monotonic()+35
        while not(pub.get_subscription_count() and sub.get_publisher_count()):
            if time.monotonic()>deadline or proc.poll() is not None:raise RuntimeError("DDS discovery failed")
            rclpy.spin_once(node,timeout_sec=.1)
        for i,(payload,label) in enumerate(scenarios()):
            ident=f"demo-{i}";msg=String();msg.data=json.dumps({"id":ident,"payload":payload})
            start=time.monotonic();pub.publish(msg)
            while ident not in responses:
                if time.monotonic()-start>15 or proc.poll() is not None:raise RuntimeError("DDS response timeout")
                rclpy.spin_once(node,timeout_sec=.1)
            reply=responses[ident]
            frames.append({"label":label,"payload":payload,"reply":reply,"roundtrip_ms":(time.monotonic()-start)*1000})
        if not frames or not any(f["reply"]["ok"] for f in frames):raise RuntimeError("no successful demo responses")
        out=Path("results/demo");out.mkdir(parents=True,exist_ok=True)
        (out/"telemetry.json").write_text(json.dumps({"project":"Robot Reflex","scope":"actual ROS 2 DDS responses to synthetic algorithm inputs; not physical robot footage","frames":frames},indent=2,allow_nan=False)+"\n")
        print(f"Recorded {len(frames)} DDS replies, {sum(f['reply']['ok'] for f in frames)} accepted")
    finally:
        proc.send_signal(signal.SIGINT)
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        node.destroy_node()
        if rclpy.ok():rclpy.shutdown()
if __name__=="__main__":main()
