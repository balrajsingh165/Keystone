// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Executor {
    function run(address target, bytes calldata data) external returns (bytes memory) {
        (bool ok, bytes memory result) = target.delegatecall(data);
        require(ok, "failed");
        return result;
    }
}
