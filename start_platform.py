"""
ClimateRisk AI - Complete Platform Startup
Starts both backend and frontend with proper configuration
"""

import subprocess
import time
import os
import sys
import threading

def print_header(title):
    print("\n" + "="*60)
    print(f"🚀 {title}")
    print("="*60)

def start_backend():
    """Start the backend API server"""
    print_header("Starting Backend Server")
    print("🔧 Initializing ClimateRisk AI API...")
    
    try:
        # Change to backend directory
        os.chdir("backend")
        
        # Start the server
        process = subprocess.Popen([
            sys.executable, "app/main.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Wait for server to start
        time.sleep(3)
        
        # Check if server is running
        import requests
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ Backend Server Started Successfully!")
                print("🌐 API available at: http://localhost:8000")
                print("📚 Documentation: http://localhost:8000/docs")
                return process
            else:
                print("❌ Backend Server Failed to Start")
                return None
        except:
            print("❌ Backend Server Not Responding")
            return None
            
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_frontend():
    """Start the frontend development server"""
    print_header("Starting Frontend Server")
    print("🎨 Initializing React Dashboard...")
    
    try:
        # Change to frontend directory
        os.chdir("../frontend")
        
        # Check if node_modules exists
        if not os.path.exists("node_modules"):
            print("📦 Installing frontend dependencies...")
            subprocess.run(["npm", "install"], check=True)
        
        # Start the development server
        print("🚀 Starting React development server...")
        process = subprocess.Popen([
            "npm", "start"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Wait for server to start
        time.sleep(10)
        
        print("✅ Frontend Server Started Successfully!")
        print("🌐 Dashboard available at: http://localhost:3000")
        return process
        
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        return None

def monitor_servers(backend_process, frontend_process):
    """Monitor both servers and handle graceful shutdown"""
    print_header("Platform Monitoring")
    print("📊 Both servers are now running...")
    print("   Backend: http://localhost:8000")
    print("   Frontend: http://localhost:3000")
    print("\n🔧 Press Ctrl+C to stop all servers")
    
    try:
        while True:
            # Check if processes are still running
            if backend_process and backend_process.poll() is not None:
                print("❌ Backend server stopped unexpectedly")
                break
                
            if frontend_process and frontend_process.poll() is not None:
                print("❌ Frontend server stopped unexpectedly")
                break
                
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down servers...")
        
        # Terminate processes
        if backend_process:
            backend_process.terminate()
            print("✅ Backend server stopped")
            
        if frontend_process:
            frontend_process.terminate()
            print("✅ Frontend server stopped")
        
        print("👋 ClimateRisk AI Platform shutdown complete")

def main():
    """Main startup function"""
    print("🌤️  CLIMERISK AI - COMPLETE PLATFORM STARTUP")
    print("============================================")
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        print("❌ Failed to start backend. Exiting...")
        return
    
    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        print("❌ Failed to start frontend. Exiting...")
        # Stop backend if frontend failed
        backend_process.terminate()
        return
    
    # Monitor both servers
    monitor_servers(backend_process, frontend_process)

if __name__ == "__main__":
    main()