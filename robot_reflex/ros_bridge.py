import json
import math

def number(value):
    if type(value) not in (int,float) or not math.isfinite(value):
        raise ValueError("finite numeric value required")
    return float(value)

def integer(value,lo,hi):
    if type(value) is not int or not lo<=value<=hi:
        raise ValueError("integer outside supported range")
    return value
from .consensus import consensus
def evaluate(payload):
    samples=payload["samples"]
    if not isinstance(samples,list) or not 1<=len(samples)<=1000:
        raise ValueError("expected 1–1000 samples")
    clean=[]
    for velocity,readings in samples:
        if not isinstance(readings,list) or len(readings)!=3:
            raise ValueError("three scalar sensors required")
        clean.append((number(velocity),[None if z is None else number(z) for z in readings]))
    out=consensus(clean)
    return {"estimates":[x for x,_ in out],"rejected":[list(r) for _,r in out]}

def respond(raw):
    request_id=None
    try:
        if len(raw)>250000: raise ValueError("request too large")
        request=json.loads(raw)
        request_id=request["id"]
        if not isinstance(request_id,str) or not 1<=len(request_id)<=128:
            raise ValueError("invalid request id")
        result=evaluate(request["payload"])
        return json.dumps({"id":request_id,"ok":True,"result":result},allow_nan=False)
    except (ValueError,TypeError,KeyError,IndexError,OverflowError) as exc:
        return json.dumps({"id":request_id,"ok":False,"error":str(exc)[:200]})

def main():
    import rclpy
    from rclpy.node import Node
    from std_msgs.msg import String
    rclpy.init()
    node=Node("robot_reflex_research_adapter")
    publisher=node.create_publisher(String,"/robot_reflex/result",10)
    def callback(msg):
        out=String();out.data=respond(msg.data);publisher.publish(out)
    subscription=node.create_subscription(String,"/robot_reflex/request",callback,10)
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally:
        node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()

if __name__=="__main__":main()
