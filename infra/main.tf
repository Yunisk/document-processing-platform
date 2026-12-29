terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

variable "my_ip" {
  description = "Your public IPv4 address, ending in /32"
  type        = string

  validation {
    condition     = can(regex("^[0-9.]+/32$", var.my_ip))
    error_message = "Use one IPv4 address, like 203.0.113.25/32."
  }
}

# Look up the newest Amazon Linux 2023 image for Arm chips
data "aws_ssm_parameter" "amazon_linux" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64"
}

resource "aws_security_group" "app" {
  name        = "document-app-terraform"
  description = "Allow SSH and the app from one IP address"

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.my_ip]
  }

  ingress {
    description = "App"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = [var.my_ip]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "app" {
  ami                         = data.aws_ssm_parameter.amazon_linux.insecure_value
  instance_type               = "t4g.micro"
  key_name                    = "document-app-key"
  vpc_security_group_ids      = [aws_security_group.app.id]
  associate_public_ip_address = true

  # Runs once, the first time the server starts
  user_data = <<-EOF
    #!/bin/bash
    dnf install -y docker git
    systemctl enable --now docker
    git clone https://github.com/Yunisk/document-processing-platform.git /opt/app
    docker build -t document-app /opt/app
  EOF

  tags = {
    Name = "document-app"
  }
}

output "server_ip" {
  value = aws_instance.app.public_ip
}