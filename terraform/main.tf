resource "aws_instance" "control_server" {
  ami                         = "ami-0d6dd9e8265d48906"
  instance_type               = "t3.micro"
  key_name                    = "ExamOps-Bootstrap"
  associate_public_ip_address = true
  vpc_security_group_ids      = [aws_security_group.examops_sg.id]
  tags = {
    Name = "ExamOps-Control"
  }
}

resource "aws_instance" "app_server" {
  ami                         = "ami-0d6dd9e8265d48906"
  instance_type               = "t3.micro"
  key_name                    = "ExamOps-Bootstrap"
  associate_public_ip_address = true
  vpc_security_group_ids      = [aws_security_group.examops_sg.id]
  tags = {
    Name = "ExamOps-Application"
  }
}
