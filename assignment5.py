import csv
import argparse
from collections import deque


class Queue:
    def __init__(self):
        self.items = deque()

    def isEmpty(self):
        return len(self.items) == 0

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        return self.items.popleft()

    def size(self):
        return len(self.items)


class Request:
    def __init__(self, request_time, file_path, processing_time):
        self.request_time = int(request_time)
        self.file_path = file_path
        self.processing_time = int(processing_time)

    def getWaitTime(self, current_second):
        return current_second - self.request_time


class Server:
    def __init__(self):
        self.current_request = None
        self.seconds_remaining = 0

    def tick(self):
        if self.current_request is not None:
            self.seconds_remaining -= 1
            if self.seconds_remaining <= 0:
                self.current_request = None

    def isBusy(self):
        return self.current_request is not None

    def startNextRequest(self, next_request):
        self.current_request = next_request
        self.seconds_remaining = next_request.processing_time


def readRequestsFromFile(input_filename):
    request_list = []

    with open(input_filename, "r", newline="") as csv_file:
        csv_reader = csv.reader(csv_file)

        for row in csv_reader:
            if len(row) == 3:
                request_time = row[0].strip()
                file_path = row[1].strip()
                processing_time = row[2].strip()

                request = Request(request_time, file_path, processing_time)
                request_list.append(request)

    return request_list


def simulateOneServer(input_filename):
    request_list = readRequestsFromFile(input_filename)

    web_server = Server()
    server_request_queue = Queue()
    wait_times = []

    current_second = 0
    next_request_index = 0

    while (
        next_request_index < len(request_list)
        or not server_request_queue.isEmpty()
        or web_server.isBusy()
    ):
        while (
            next_request_index < len(request_list)
            and request_list[next_request_index].request_time == current_second
        ):
            server_request_queue.enqueue(request_list[next_request_index])
            next_request_index += 1

        if (not web_server.isBusy()) and (not server_request_queue.isEmpty()):
            next_request = server_request_queue.dequeue()
            wait_times.append(next_request.getWaitTime(current_second))
            web_server.startNextRequest(next_request)

        web_server.tick()
        current_second += 1

    average_wait_time = sum(wait_times) / len(wait_times) if wait_times else 0
    print("Average wait time with 1 server: {:.4f} seconds".format(average_wait_time))
    return average_wait_time


def simulateManyServers(input_filename, number_of_servers):
    request_list = readRequestsFromFile(input_filename)

    server_list = []
    server_queue_list = []
    wait_times = []

    for _ in range(number_of_servers):
        server_list.append(Server())
        server_queue_list.append(Queue())

    current_second = 0
    next_request_index = 0
    round_robin_index = 0

    while (
        next_request_index < len(request_list)
        or any(not queue.isEmpty() for queue in server_queue_list)
        or any(server.isBusy() for server in server_list)
    ):
        while (
            next_request_index < len(request_list)
            and request_list[next_request_index].request_time == current_second
        ):
            server_queue_list[round_robin_index].enqueue(request_list[next_request_index])
            next_request_index += 1
            round_robin_index = (round_robin_index + 1) % number_of_servers

        for server_index in range(number_of_servers):
            if (
                not server_list[server_index].isBusy()
                and not server_queue_list[server_index].isEmpty()
            ):
                next_request = server_queue_list[server_index].dequeue()
                wait_times.append(next_request.getWaitTime(current_second))
                server_list[server_index].startNextRequest(next_request)

        for server in server_list:
            server.tick()

        current_second += 1

    average_wait_time = sum(wait_times) / len(wait_times) if wait_times else 0
    print(
        "Average wait time with {} servers: {:.4f} seconds".format(
            number_of_servers, average_wait_time
        )
    )
    return average_wait_time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="CSV file containing request data")
    parser.add_argument(
        "--servers",
        type=int,
        help="Number of servers to simulate"
    )

    arguments = parser.parse_args()

    if arguments.servers is None:
        simulateOneServer(arguments.file)
    else:
        simulateManyServers(arguments.file, arguments.servers)


if __name__ == "__main__":
    main()