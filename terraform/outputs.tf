output "control_server_ip" {
  value = aws_instance.control_server.public_ip
}

output "app_server_ip" {
  value = aws_instance.app_server.public_ip
}
