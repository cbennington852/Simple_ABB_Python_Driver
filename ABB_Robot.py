import requests
from requests.auth import HTTPBasicAuth
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
import time
import numpy as np
from typing import NamedTuple
import sys

class CartesianPoint:
    def __init__(self, x, y, z, q1, q2, q3 , q4):
        self.x = x
        self.y = y
        self.z = z
        self.q1 = q1
        self.q2 = q2
        self.q3 = q3
        self.q4 = q4


    def __str__(self):
        return (f"CartesianPoint(x={self.x}, y={self.y}, z={self.z}, "
            f"q1={self.q1}, q2={self.q2}, q3={self.q3}, q4={self.q4},)")

class JointTarget:
    def __init__(self, rax_1, rax_2, rax_3, rax_4, rax_5, rax_6):
        self.rax_1 = rax_1
        self.rax_2 = rax_2
        self.rax_3 = rax_3
        self.rax_4 = rax_4
        self.rax_5 = rax_5
        self.rax_6 = rax_6
    def __str__(self):
        return (f"JointTarget(rax_1={self.rax_1}, rax_2={self.rax_2}, rax_3={self.rax_3}, "
                f"rax_4={self.rax_4}, rax_5={self.rax_5}, rax_6={self.rax_6})")


get_headers = {
    "Accept": "application/hal+json;v=2.0",
}

post_headers = {
    "Accept": "application/json",
    "Content-Type": "application/x-www-form-urlencoded;v=2.0",
}


class ABB_Robot():


    def __init__(
            self,
            ROBOT_IP = "10.1.1.130",
            username = "Admin",
            password = "robotics",
            TASK = "T_ROB1",
            MODULE = "MainModule"
        ) -> None:
        self.ROBOT_IP = ROBOT_IP
        self.BASE_URL = f"https://{ROBOT_IP}"
        self.TASK = TASK
        self.MODULE = MODULE
        self.session = requests.Session()
        self.session.auth = HTTPBasicAuth(username, password)
        self.session.verify = False
        self._closed = False
        if self._request_mastership():
            pass
        else:
            raise ValueError("Mastership Request Failed.")

    def close(self):
        if self._closed:
            return
        self._closed = True
        self._release_mastership()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def __del__(self):
        if getattr(sys, "is_finalizing", lambda: True)():
            return
        try:
            self.close()
        except Exception:
            pass


    def _request_mastership(self) -> bool:
        resp = self.session.post(
            f"{self.BASE_URL}/rw/mastership/edit/request",
            headers=post_headers,
        )
        print("Request Mastership ->", resp.status_code, resp.text)
        return resp.status_code in (200, 204)


    def _release_mastership(self) -> None:
        resp = self.session.post(
            f"{self.BASE_URL}/rw/mastership/edit/release",
            headers=post_headers,
        )
        print("Release Mastership ->", resp.status_code, resp.text)

    def _set_rapid_value(self , task: str, module: str, symbol: str, rapid_value: str) -> bool:
        """
        Write a RAPID-formatted literal string to an existing VAR or PERS symbol.
        Examples of rapid_value:
        - num:    "250" or "12.5"
        - bool:   "TRUE" or "FALSE"
        - string: '"Pick_Station_1"'   (inner double quotes required)
        - record: "[[500, 0, 400], [0, 1, 0, 0], [0, 0, 0, 0], [9E9, 9E9, 9E9, 9E9, 9E9, 9E9]]"
        """
        url = f"{self.BASE_URL}/rw/rapid/symbol/RAPID/{task}/{module}/{symbol}/data"
        resp = self.session.post(
            url,
            params={"action": "set"},
            data={"value": rapid_value},
            headers=post_headers,
        )
        print(f"POST {symbol} = {rapid_value} -> {resp.status_code}")
        if resp.status_code not in (200, 204):
            print("Error body:", resp.text)
            return False
        return True


    def _get_rapid_value(self , task: str, module: str, symbol: str):
        """Read the current value of a RAPID symbol."""
        url = f"{self.BASE_URL}/rw/rapid/symbol/RAPID/{task}/{module}/{symbol}/data"
        resp = self.session.get(url, headers=get_headers)
        resp.raise_for_status()
        return resp.json()

    def _get_rapid_raw_value(self, task: str, module: str, symbol: str) -> str:
        """Return just the RAPID value string (e.g. '0', '300', '"Bracket_A1"') without metadata."""
        url = f"{self.BASE_URL}/rw/rapid/symbol/RAPID/{task}/{module}/{symbol}/data"
        resp = self.session.get(url, headers=get_headers)
        resp.raise_for_status()
        payload = resp.json()

        for entry in payload.get("state", []):
            if entry.get("_type") == "rap-data":
                return entry["value"]

        raise ValueError(f"No rapid-data entry found for {symbol}: {payload}")

    def get_joint_pose(self) -> JointTarget:
        return JointTarget(
            rax_1=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rax_1")),
            rax_2=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rax_2")),
            rax_3=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rax_3")),
            rax_4=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rax_4")),
            rax_5=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rax_5")),
            rax_6=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rax_6")),
        )

    def get_cartesian_pose(self) -> CartesianPoint:
        return CartesianPoint(
            x=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "pos_x")),
            y=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "pos_y")),
            z=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "pos_z")),
            q1=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rot_q1")),
            q2=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rot_q2")),
            q3=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rot_q3")),
            q4=float(self._get_rapid_raw_value(self.TASK , self.MODULE , "rot_q4")),
        )

    def move_to_cartesian_pose(self , target_pos : CartesianPoint):
        self._set_rapid_value(self.TASK , self.MODULE , "reg_1" , str(target_pos.x))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_2" , str(target_pos.y))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_3" , str(target_pos.z))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_4" , str(target_pos.q1))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_5" , str(target_pos.q2))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_6" , str(target_pos.q3))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_7" , str(target_pos.q4))

        self._set_rapid_value(self.TASK , self.MODULE , "RPC_State" , '1')
        curr_rpc = self._get_rapid_raw_value(self.TASK , self.MODULE , "RPC_State")
        while curr_rpc != '0':
            time.sleep(0.3)
            curr_rpc = self._get_rapid_raw_value(self.TASK , self.MODULE , "RPC_State")
            print(f"Current RPC: {curr_rpc}")

    def move_to_joint_pose(self , target_pos : JointTarget):
        self._set_rapid_value(self.TASK , self.MODULE , "reg_1" , str(target_pos.rax_1))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_2" , str(target_pos.rax_2))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_3" , str(target_pos.rax_3))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_4" , str(target_pos.rax_4))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_5" , str(target_pos.rax_5))
        self._set_rapid_value(self.TASK , self.MODULE , "reg_6" , str(target_pos.rax_6))

        self._set_rapid_value(self.TASK , self.MODULE , "RPC_State" , '2')
        while self._get_rapid_raw_value(self.TASK , self.MODULE , "RPC_State") != '0':
            time.sleep(0.3)