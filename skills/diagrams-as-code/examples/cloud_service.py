from argparse import ArgumentParser
from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import EC2
from diagrams.aws.network import ELB
from diagrams.aws.storage import S3


def main():
    parser = ArgumentParser(description="Render a small AWS service diagram.")
    parser.add_argument("output", type=Path, help="output stem without an extension")
    parser.add_argument("--format", choices=("png", "jpg", "svg", "pdf", "dot"),
                        action="append", dest="formats")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with Diagram("Cloud service", filename=str(args.output.resolve()),
                 show=False, direction="LR", outformat=args.formats or ["png"]):
        with Cluster("AWS application"):
            entry = ELB("HTTPS")
            service = EC2("Service")
            storage = S3("Artifacts")
        entry >> service >> Edge(label="writes") >> storage


if __name__ == "__main__":
    main()
