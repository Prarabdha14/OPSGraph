import os
import subprocess
import time

def simulate_bad_deploy():
    """
    Simulates a 'Bad Deploy' by updating the docker-compose environment 
    with a WRONG URL for the Auth Service.
    """
    print("Simulating BAD DEPLOY...")
    print("Scenario: An engineer updated the AUTH_SERVICE_URL to a typo'd address.")
    print("Stopping Auth Service to simulate 'Connection Refused' error...")
    
    try:
        subprocess.run(["docker", "compose", "stop", "auth-service"], check=True)
        print("\nAUTH-SERVICE IS NOW DOWN.")
        print("Everything dependent on it (API-SERVICE) should now be failing.")
        print("Check Loki logs for 'auth_unreachable' errors.")
        
        time.sleep(10)
        
        print("\nSRE ACTION REQUIRED: Run 'docker compose start auth-service' to fix.")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    simulate_bad_deploy()
