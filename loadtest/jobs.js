import http from "k6";
import { check } from "k6";

export const options = { vus: 10, duration: "30s" };

export default function () {
  const response = http.post("http://localhost:8000/jobs/",
    JSON.stringify({name:"load-job", task_type:"echo", payload:{from:"k6"}, priority:5}),
    {headers: {"Content-Type":"application/json"}});
  check(response, {"job accepted (201)": (r) => r.status === 201});
}
