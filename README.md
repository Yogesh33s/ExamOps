# ExamOps — Cloud-Based Online Examination & Infrastructure Monitoring System

**ExamOps** is an end-to-end DevOps project that automates cloud infrastructure provisioning, application deployment, configuration state enforcement, and real-time health monitoring for an online examination platform.

Instead of manually configuring a single virtual machine, ExamOps separates infrastructure management from application hosting across two AWS EC2 instances using **Terraform**, **Ansible**, **Puppet**, and **Nagios Core**.

---

## 🏗️ System Architecture

```text
                        ┌───────────────────────────────────────┐
                        │           ExamOps-Control             │
                        │      Ubuntu 24.04 (AWS EC2)           │
                        │                                       │
                        │  • Terraform (Infrastructure as Code) │
                        │  • Ansible   (App Deployment)         │
                        │  • Puppet Master (State Enforcement)  │
                        │  • Nagios Core (HTTP & Host Monitor)  │
                        └───────────────────┬───────────────────┘
                                            │
                       SSH / Puppet Agent / HTTP Health Checks
                                            │
                                            ▼
                        ┌───────────────────────────────────────┐
                        │         ExamOps-Application           │
                        │      Ubuntu 24.04 (AWS EC2)           │
                        │                                       │
                        │  • Nginx Reverse Proxy (Port 80)      │
                        │  • Python Flask Web App (Port 5000)   │
                        │  • SQLite Database                    │
                        │  • Puppet Agent                       │
                        └───────────────────────────────────────┘
🛠️ Tech Stack & DevOps WorkflowLayerTechnologyRole in ExamOpsCloud PlatformAWS EC2 (Ubuntu 24.04)Hosts the isolated ExamOps-Control and ExamOps-Application servers.Provisioning (IaC)TerraformAutomates creation of EC2 instances, security groups, and network rules.DeploymentAnsibleInstalls dependencies, configures Nginx reverse proxy, and registers examops.service via systemd.Configuration ManagementPuppetEnforces baseline system state and prevents configuration drift across nodes.MonitoringNagios CoreContinuously monitors host uptime and HTTP status (200 OK) via a live web dashboard.Web ApplicationPython Flask, Nginx, SQLiteDelivers student/admin authentication, exam management, and automated result evaluation.📂 Repository StructurePlaintextExamOps/
├── terraform/       # AWS EC2 & Security Group infrastructure definitions (.tf)
├── ansible/         # Inventory, ansible.cfg, and application deployment playbooks
├── puppet/          # Puppet Master site manifest (site.pp) for configuration enforcement
├── nagios/          # Nagios Core host and HTTP service monitoring definitions (.cfg)
├── app/             # Python Flask online examination web application & templates
└── .gitignore       # Excludes Terraform state files, PEM keys, and local SQLite DBs


✨ Key FeaturesAutomated Cloud Provisioning: Reproducible AWS infrastructure setup using Terraform configuration files.Zero-Touch App Deployment: Push-based deployment with Ansible that sets up Nginx as a reverse proxy (routing public port 80 traffic to Flask on port 5000) and configures automatic service recovery (Restart=always).Drift-Free Server State: Pull-based configuration management using Puppet Master and Puppet Agent.Real-Time Uptime & HTTP Monitoring: Nagios Core dashboard (http://<CONTROL_IP>/nagios4) protected with Digest authentication (nagiosadmin), verifying both server reachability and application HTTP health.Online Examination Portal: Role-based access for administrators (managing exams and questions) and students (attempting exams and viewing instant results).

🚀 Quick Access & Verification
Provision Infrastructure (terraform/):Bashcd terraform && terraform init && terraform apply
Deploy Application (ansible/):Bashcd ansible && ansible-playbook playbooks/deploy.yml
Access Live Endpoints:ExamOps Web Application: http://<APPLICATION_PUBLIC_IP>
Nagios Monitoring Dashboard: http://<CONTROL_PUBLIC_IP>/nagios4

👨‍💻 AuthorYogesh — B.Tech Computer Science & Engineering
