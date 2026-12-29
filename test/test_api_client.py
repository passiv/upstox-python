import unittest
from multiprocessing.pool import ThreadPool
from unittest.mock import patch

from upstox_client import ApiClient, PortfolioApi


class TestApiClient(unittest.TestCase):
    @patch('upstox_client.api_client.ThreadPool')
    @patch.object(ApiClient, 'request')
    def test_sync_request_skips_thread_pool(self, request, pool):
        api = PortfolioApi(ApiClient())
        response = api.get_holdings('2.0', _preload_content=False)
        self.assertIs(response, request.return_value)
        del api
        pool.assert_not_called()

    @patch('upstox_client.api_client.ThreadPool', wraps=ThreadPool)
    @patch.object(ApiClient, 'request')
    def test_async_requests_share_one_thread_pool(self, request, pool):
        api = PortfolioApi(ApiClient())
        for _ in range(2):
            result = api.get_holdings('2.0', async_req=True, _preload_content=False)
            self.assertIs(result.get(timeout=5), request.return_value)
        pool.assert_called_once_with()
